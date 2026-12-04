# Componentes de varianza de los modelos principales de RQ1 y RQ2 y diagnósticos de RQ2 (D-055).
# POST HOC, pedido por la revisión editorial de la v0.6 (G-12): no cambia ningún modelo ni estimación.
# Reajusta los mismos modelos con los mismos datos; antes de exportar, cada reajuste debe reproducir los
# efectos fijos publicados (diferencia máxima <= 0,005 en la escala del coeficiente). Si no, se detiene.
#   RQ1 A1: GLMM de acceso en inglés en las 20 imputaciones (estructura de results/tables/rq1_a1.csv);
#           varianzas, DT y correlación promediadas sobre las imputaciones.
#   RQ2 A1-A3: GLMM con la estructura de results/tables/rq2_estructura.csv; además, comprobación de los
#           residuos por simulación al modo de DHARMa (DHARMa no se pudo instalar en el contenedor:
#           implementación propia del mismo procedimiento, 1000 simulaciones incondicionales (D-059), residuos
#           cuantílicos aleatorizados; prueba KS de uniformidad y razón de dispersión por simulación).
#   RQ3: los componentes de A1 ya están en results/tables/rq3b_a1_varcorr.csv (se copian aquí); los datos
#        de A2 están en data/private y no se reajustan.
# Uso (desde la raíz): Rscript analysis/manuscrito/varianzas_componentes.R [rq1] [rq2]
# Salidas: results/tables/varianzas_componentes.csv, results/tables/rq2_diag_simulacion.csv,
#          results/tables/varianzas_sessioninfo.txt
suppressPackageStartupMessages({library(lme4)})
args <- commandArgs(TRUE)
que <- if (length(args)) args else c("rq1", "rq2")
SEED <- 20261202
NSIM <- 1000   # D-059 (antes 250)
TOL <- 0.005
ctrl <- glmerControl(optimizer = "bobyqa", optCtrl = list(maxfun = 2e5))
sig <- function(d) { for (k in names(d)) if (is.numeric(d[[k]])) d[[k]] <- signif(d[[k]], 6); d }
f_out <- "results/tables/varianzas_componentes.csv"
prev <- if (file.exists(f_out)) read.csv(f_out, stringsAsFactors = FALSE) else NULL
if (!is.null(prev)) for (k in c("termino2", "avisos")) prev[[k]][is.na(prev[[k]])] <- ""

vc_tabla <- function(f) {
  v <- as.data.frame(VarCorr(f))
  data.frame(grupo = v$grp, termino1 = v$var1, termino2 = ifelse(is.na(v$var2), "", v$var2),
             varianza = ifelse(is.na(v$var2), v$vcov, NA), dt_o_cor = v$sdcor, stringsAsFactors = FALSE)
}
problemas <- function(f) {
  msg <- c(f@optinfo$conv$lme4$messages, if (isSingular(f)) "singular")
  if (length(msg)) paste(msg, collapse = "; ") else ""
}
res <- list()

# ---------------- RQ1 A1 ----------------
if ("rq1" %in% que) {
  o <- read.csv("data/processed/rq1/rq1_obs.csv", stringsAsFactors = FALSE)
  it <- read.csv("data/processed/rq1/rq1_items.csv", stringsAsFactors = FALSE)
  imp <- read.csv("data/processed/rq1/rq1_aoa_imp.csv", stringsAsFactors = FALSE)
  o <- merge(o, it[, c("concept_id", "equivalencia", "pos_prevista", "cognado_num", "aoa_z", "conc_z",
                       "freq_en_z", "freq_es_z")], by = "concept_id")
  stopifnot(nrow(o) == 5510)
  o$equiv <- factor(o$equivalencia, levels = c("buena", "dudosa", "no_equivalente"))
  o$cat <- factor(o$pos_prevista, levels = c("sustantivo", "verbo", "adjetivo"))
  o$freq_z <- ifelse(o$lang == "en", o$freq_en_z, o$freq_es_z)
  o <- o[order(o$lang, o$child_id, o$concept_id), ]
  d <- o[o$lang == "en", ]
  pub <- read.csv("results/tables/rq1_a1.csv", stringsAsFactors = FALSE)
  pub <- pub[pub$analisis == "A1_acceso_EN_imp", ]
  re <- unique(pub$estructura); stopifnot(length(re) == 1)
  form <- as.formula(paste("acceso ~ curso_c + aoa_z + conc_z + freq_z + cognado_num + equiv + cat +", re))
  fits <- lapply(1:20, function(m) {
    im <- imp[imp$imp == m, ]
    dm <- d; dm$aoa_z <- im$aoa_z[match(dm$concept_id, im$concept_id)]
    stopifnot(!anyNA(dm$aoa_z))
    glmer(form, dm, family = binomial, control = ctrl)
  })
  est <- rowMeans(sapply(fits, fixef))
  dif <- max(abs(est[pub$termino] - pub$est))
  cat("RQ1 A1: diferencia máxima con los efectos fijos publicados =", signif(dif, 3), "\n")
  stopifnot(dif <= TOL)
  vt <- lapply(fits, vc_tabla)
  v <- vt[[1]]
  v$varianza <- rowMeans(sapply(vt, `[[`, "varianza"))
  v$dt_o_cor <- rowMeans(sapply(vt, `[[`, "dt_o_cor"))
  pr <- vapply(fits, problemas, "")
  res$rq1 <- data.frame(pregunta = "RQ1", modelo = "A1 access (English), mean of 20 imputations",
                        estructura = re, v, n = nobs(fits[[1]]), dif_max_efectos_fijos = dif,
                        avisos = paste(unique(pr[pr != ""]), collapse = " | "), stringsAsFactors = FALSE)
}

# ---------------- RQ2 A1-A3 ----------------
if ("rq2" %in% que) {
  o <- read.csv("data/processed/rq2/rq2_obs.csv", stringsAsFactors = FALSE)
  stopifnot(nrow(o) == 8267, length(unique(o$child_id)) == 58)
  o$lengua <- factor(o$lang, levels = c("es", "en"))
  o$en <- as.numeric(o$lang == "en"); o$es <- as.numeric(o$lang == "es")
  o$curso_c <- o$grade - 5
  o$cat <- factor(o$pos_prevista, levels = c("sustantivo", "verbo", "adjetivo"))
  EXCL <- c("no_palabra", "otra_lengua", "derivacion_inventada")
  d <- o[!(o$estado_lexico %in% EXCL), ]
  d$y_otr <- as.numeric(d$sig_n1 == "OTR")
  d$y_par <- ifelse(d$sig_n1 %in% c("PAR", "SIN"), as.numeric(d$sig_n1 == "PAR"), NA)
  d$y_forma <- as.numeric(d$forma != "ninguna")
  RES <- c(A1 = "y_otr", A2 = "y_par", A3 = "y_forma")
  ETQ <- c(A1 = "No meaning relation", A2 = "Paradigmatic vs. syntagmatic", A3 = "Any form relation")
  RE <- c(corr = "(1 + en | concept_id) + (1 + en | child_id)",
          sincorr = "(0 + es | concept_id) + (0 + en | concept_id) + (0 + es | child_id) + (0 + en | child_id)",
          interceptos = "(1 | concept_id) + (1 | child_id)")
  estr <- read.csv("results/tables/rq2_estructura.csv", stringsAsFactors = FALSE)
  pub <- read.csv("results/tables/rq2_estimandos.csv", stringsAsFactors = FALSE)
  diag <- list()
  set.seed(SEED)
  for (a in names(RES)) {
    y <- RES[[a]]; da <- d[!is.na(d[[y]]), ]
    re <- RE[[estr$estructura[estr$resultado == a]]]
    stopifnot(nrow(da) == estr$n[estr$resultado == a])
    f <- glmer(as.formula(paste(y, "~ lengua * curso_c + cat +", re)), da, family = binomial, control = ctrl)
    b <- fixef(f)
    mine <- c(lengua_EN_vs_ES = b[["lenguaen"]], curso_ES = b[["curso_c"]],
              curso_EN = b[["curso_c"]] + b[["lenguaen:curso_c"]], lengua_x_curso = b[["lenguaen:curso_c"]],
              cat_verbo = b[["catverbo"]], cat_adjetivo = b[["catadjetivo"]])
    p <- pub[pub$resultado == a, ]
    dif <- max(abs(mine[p$termino] - p$log_or))
    cat("RQ2", a, ": diferencia máxima con los efectos fijos publicados =", signif(dif, 3), "\n")
    stopifnot(dif <= TOL)
    res[[a]] <- data.frame(pregunta = "RQ2", modelo = paste(a, ETQ[[a]]), estructura = re, vc_tabla(f),
                           n = nobs(f), dif_max_efectos_fijos = dif, avisos = problemas(f), stringsAsFactors = FALSE)
    # Residuos por simulación (procedimiento de DHARMa; simulación incondicional, nuevos efectos aleatorios)
    sim <- as.matrix(simulate(f, nsim = NSIM, seed = SEED + match(a, names(RES))))
    obs <- da[[y]]
    lo <- rowMeans(sim < obs); hi <- rowMeans(sim <= obs)
    q <- ifelse(lo == hi, lo, runif(length(obs), lo, hi))
    ks <- suppressWarnings(ks.test(q, "punif"))
    fit_sim <- rowMeans(sim)
    spread <- function(x) var(x - fit_sim)
    s_obs <- spread(obs); s_sim <- apply(sim, 2, spread)
    p_disp <- min(1, 2 * min(mean(s_sim >= s_obs), mean(s_sim <= s_obs)))
    diag[[a]] <- data.frame(resultado = a, n = length(obs), nsim = NSIM, ks_D = unname(ks$statistic),
                            ks_p = ks$p.value, dispersion_razon = s_obs / mean(s_sim), dispersion_p = p_disp)
  }
  write.csv(sig(do.call(rbind, diag)), "results/tables/rq2_diag_simulacion.csv", row.names = FALSE)
  print(do.call(rbind, diag))
}

# ---------------- RQ3 A1 (ya exportado por 14_rq3_ancla_modelos.R) ----------------
v3 <- read.csv("results/tables/rq3b_a1_varcorr.csv", stringsAsFactors = FALSE)
res$rq3 <- data.frame(pregunta = "RQ3", modelo = "A1 cross-network difference (anchor design)",
                      estructura = "(1 | participante) + (1 + lengua + grupo_c + lengua:grupo_c || concept_id)",
                      grupo = sub("\\.[0-9]+$", "", v3$grp), termino1 = ifelse(is.na(v3$var1), "", v3$var1),
                      termino2 = ifelse(is.na(v3$var2), "", v3$var2),
                      varianza = ifelse(is.na(v3$var2), v3$vcov, NA), dt_o_cor = v3$sdcor,
                      n = NA, dif_max_efectos_fijos = NA, avisos = "", stringsAsFactors = FALSE)

nuevo <- do.call(rbind, res)
if (!is.null(prev)) nuevo <- rbind(prev[!(prev$pregunta %in% unique(nuevo$pregunta)), ], nuevo)
nuevo <- nuevo[order(nuevo$pregunta), ]
write.csv(sig(nuevo), f_out, row.names = FALSE)
writeLines(capture.output(sessionInfo()), "results/tables/varianzas_sessioninfo.txt")
print(nuevo[, c("pregunta", "modelo", "grupo", "termino1", "termino2", "varianza", "dt_o_cor")])
