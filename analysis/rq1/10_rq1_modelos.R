# RQ1 · Modelos (SAP: docs/analysis-plans/rq1.md, D-032). Exploratorio planificado.
# Uso: Rscript analysis/rq1/10_rq1_modelos.R [a1] [a2] [a3] [sens] [e] [diag] [ph]
# Orden: a1 antes de e, diag y ph (leen fits_a1.rds). Cambios tras la revisión tier 2: D-033.
# Requiere: 10_rq1_datos.R. Salidas: results/tables/rq1_*.csv
suppressPackageStartupMessages({library(lme4); library(blme)})
args <- commandArgs(TRUE)
que <- if (length(args)) args else c("a1", "a2", "a3", "sens", "e", "diag", "ph")
M <- 20
SEED <- 20261106
ctrl <- glmerControl(optimizer = "bobyqa", optCtrl = list(maxfun = 2e5))
dir.create("results/tables", recursive = TRUE, showWarnings = FALSE)
out <- function(x, f) write.csv(x, file.path("results/tables", f), row.names = FALSE)
sig <- function(d) { for (k in names(d)) if (is.numeric(d[[k]])) d[[k]] <- signif(d[[k]], 6); d }

# ---------- datos ----------
o <- read.csv("data/processed/rq1/rq1_obs.csv", stringsAsFactors = FALSE)
it <- read.csv("data/processed/rq1/rq1_items.csv", stringsAsFactors = FALSE)
imp <- read.csv("data/processed/rq1/rq1_aoa_imp.csv", stringsAsFactors = FALSE)
o <- merge(o, it[, c("concept_id", "equivalencia", "pos_prevista", "cognado_num", "aoa_z", "conc_z",
                     "freq_en_z", "freq_es_z", "fam_z", "orto_z")], by = "concept_id")
stopifnot(nrow(o) == 5510)
o$equiv <- factor(o$equivalencia, levels = c("buena", "dudosa", "no_equivalente"))
o$cat <- factor(o$pos_prevista, levels = c("sustantivo", "verbo", "adjetivo"))
o$freq_z <- ifelse(o$lang == "en", o$freq_en_z, o$freq_es_z)
o$lengua <- factor(o$lang, levels = c("es", "en"))
o$en <- as.numeric(o$lang == "en")
o$es <- as.numeric(o$lang == "es")
o$cog_bin <- as.numeric(o$cognado_num > 0)
o$curso_f <- factor(o$grade)
o <- o[order(o$lang, o$child_id, o$concept_id), ]
o$aoa_obs <- o$aoa_z

# m = 0: casos completos (S1); m >= 1: imputación m
con_aoa <- function(d, m) {
  if (m == 0) return(d[!is.na(d$aoa_obs), ])
  im <- imp[imp$imp == m, ]
  d$aoa_z <- im$aoa_z[match(d$concept_id, im$concept_id)]
  stopifnot(!anyNA(d$aoa_z)); d
}

FOCAL <- c("curso_c", "aoa_z", "conc_z", "freq_z", "cognado_num")
FIX <- "curso_c + aoa_z + conc_z + freq_z + cognado_num + equiv + cat"
RE_EN <- c("(1 + curso_c | concept_id) + (1 | child_id)",
           "(1 + curso_c || concept_id) + (1 | child_id)",
           "(1 | concept_id) + (1 | child_id)")
FIX_J <- "0 + lengua + lengua:(curso_c + aoa_z + conc_z + freq_z + cognado_num + equiv + cat)"
RE_J <- c("(1 + en | concept_id) + (1 + en | child_id)",
          "(0 + es | concept_id) + (0 + en | concept_id) + (0 + es | child_id) + (0 + en | child_id)",
          "(1 | concept_id) + (1 | child_id)")

problemas <- function(f) {
  msg <- c(f@optinfo$conv$lme4$messages, if (isSingular(f)) "singular")
  if (length(msg)) paste(msg, collapse = "; ") else ""
}
ajusta <- function(form, d, bayes = FALSE) {
  if (!bayes) return(glmer(as.formula(form), d, family = binomial, control = ctrl))
  # Reserva ante separación (SAP A2): normal(0, 2,5) en las pendientes; 10 en los interceptos de lengua
  p <- ncol(model.matrix(lme4::nobars(as.formula(form)), d))
  sds <- rep(2.5, p); sds[grepl("^lengua(es|en)$", colnames(model.matrix(lme4::nobars(as.formula(form)), d)))] <- 10
  bglmer(as.formula(form), d, family = binomial, control = ctrl,
         fixef.prior = normal(cov = diag(sds^2)), cov.prior = NULL)
}
# Elige la estructura aleatoria (regla de reserva) con el conjunto de referencia
elige <- function(dv, fix, res, d) {
  for (i in seq_along(res)) {
    f <- ajusta(paste(dv, "~", fix, "+", res[i]), d)
    if (problemas(f) == "") return(list(re = res[i], nivel = i, fit = f))
  }
  list(re = res[length(res)], nivel = length(res), fit = f)
}
separacion <- function(f) any(sqrt(diag(as.matrix(vcov(f)))) > 10)

# Rubin
rubin <- function(E, V, nombres) {
  E <- matrix(E, nrow = length(nombres)); V <- matrix(V, nrow = length(nombres))
  m <- ncol(E); q <- rowMeans(E); U <- rowMeans(V)
  B <- if (m > 1) apply(E, 1, var) else 0 * q
  Tt <- U + (1 + 1 / m) * B
  r <- (1 + 1 / m) * B / U
  gl <- ifelse(r > 0, (m - 1) * (1 + 1 / r)^2, Inf); gl[gl > 1e6] <- Inf
  se <- sqrt(Tt); tq <- qt(0.975, gl)
  data.frame(termino = nombres, est = q, ee = se, gl = gl, p = 2 * pt(-abs(q / se), gl),
             ic_inf = q - tq * se, ic_sup = q + tq * se, lambda = ifelse(Tt > 0, (1 + 1 / m) * B / Tt, 0))
}
pool_fits <- function(fits) {
  nm <- names(fixef(fits[[1]]))
  rubin(sapply(fits, fixef), sapply(fits, function(f) diag(as.matrix(vcov(f)))), nm)
}
# Contrastes lineales (p. ej., EN − ES) combinados
pool_contr <- function(fits, L) {
  E <- sapply(fits, function(f) as.vector(L %*% fixef(f)))
  V <- sapply(fits, function(f) diag(L %*% as.matrix(vcov(f)) %*% t(L)))
  rubin(E, V, rownames(L))
}
# Efecto marginal medio (puntos porcentuales), condicionado a los efectos aleatorios
ame <- function(f, d, v) {
  d1 <- d; d0 <- d
  if (v %in% c("cognado_num", "cog_bin")) { d1[[v]] <- 1; d0[[v]] <- 0 }
  else { d1[[v]] <- d[[v]] + 0.5; d0[[v]] <- d[[v]] - 0.5 }
  100 * mean(predict(f, d1, type = "response") - predict(f, d0, type = "response"))
}
tabla <- function(fits, datos, vars, etiqueta, info) {
  t <- pool_fits(fits)
  t$or <- exp(t$est); t$or_inf <- exp(t$ic_inf); t$or_sup <- exp(t$ic_sup)
  t$focal <- t$termino %in% vars
  t$p_holm <- NA; t$p_holm[t$focal] <- p.adjust(t$p[t$focal], "holm")
  t$ame_pp <- NA
  for (v in intersect(vars, t$termino))
    t$ame_pp[t$termino == v] <- mean(mapply(function(f, d) ame(f, d, v), fits, datos))
  cbind(analisis = etiqueta, t, info)
}
info_fits <- function(fits, datos, re, nivel, bayes = FALSE) {
  pr <- vapply(fits, problemas, "")
  data.frame(estructura = re, nivel_reserva = nivel, bglmer = bayes, m = length(fits),
             n_obs = nrow(datos[[1]]), n_items = length(unique(datos[[1]]$concept_id)),
             n_ninos = length(unique(datos[[1]]$child_id)),
             ajustes_con_aviso = sum(pr != ""), avisos = paste(unique(pr[pr != ""]), collapse = " | "))
}

# Ajusta un modelo en las M imputaciones (o en casos completos si ms = 0)
corre <- function(dv, fix, res, d, ms = 1:M, conjunto = FALSE, re_fijo = NULL) {
  datos <- lapply(ms, function(m) con_aoa(d, m))
  # re_fijo: misma estructura aleatoria que el análisis imputado (S1 comparable; D-033)
  el <- if (is.null(re_fijo)) elige(dv, fix, res, datos[[1]]) else
    list(re = re_fijo, nivel = match(re_fijo, res), fit = ajusta(paste(dv, "~", fix, "+", re_fijo), datos[[1]]))
  form <- paste(dv, "~", fix, "+", el$re)
  fits <- c(list(el$fit), lapply(datos[-1], function(x) ajusta(form, x)))
  bayes <- FALSE
  if (conjunto && any(vapply(fits, separacion, TRUE))) {
    bayes <- TRUE
    fits <- lapply(datos, function(x) ajusta(form, x, bayes = TRUE))
  }
  list(fits = fits, datos = datos, re = el$re, nivel = el$nivel, bayes = bayes)
}

# Contraste conjunto de k coeficientes combinado entre imputaciones (D1; Li, Raghunathan y Rubin, 1991)
d1_test <- function(fits, terms) {
  m <- length(fits); k <- length(terms)
  Q <- sapply(fits, function(f) fixef(f)[terms])
  U <- Reduce(`+`, lapply(fits, function(f) as.matrix(vcov(f))[terms, terms])) / m
  qb <- rowMeans(Q); B <- cov(t(Q))
  r <- (1 + 1 / m) * sum(diag(B %*% solve(U))) / k
  Fst <- as.numeric(t(qb) %*% solve(U) %*% qb) / (k * (1 + r))
  t_ <- k * (m - 1)
  v <- if (t_ > 4) 4 + (t_ - 4) * (1 + (1 - 2 / t_) / r)^2 else t_ * (1 + 1 / k) * (1 + 1 / r)^2 / 2
  list(F = Fst, gl2 = v, p = pf(Fst, k, v, lower.tail = FALSE))
}

d_en <- o[o$lang == "en", ]
L_dif <- function(fits, vars) {
  nm <- names(fixef(fits[[1]]))
  L <- t(sapply(vars, function(v) {
    x <- setNames(rep(0, length(nm)), nm)
    x[paste0("lenguaen:", v)] <- 1; x[paste0("lenguaes:", v)] <- -1; x }))
  rownames(L) <- paste0("dif_EN-ES:", vars); L
}
conjunto_tabla <- function(r, etiqueta) {
  t <- pool_fits(r$fits)
  t$or <- exp(t$est); t$or_inf <- exp(t$ic_inf); t$or_sup <- exp(t$ic_sup)
  dif <- pool_contr(r$fits, L_dif(r$fits, FOCAL))
  dif$or <- exp(dif$est); dif$or_inf <- exp(dif$ic_inf); dif$or_sup <- exp(dif$ic_sup)
  h3 <- dif$termino %in% paste0("dif_EN-ES:", c("curso_c", "cognado_num"))
  dif$p_holm <- NA; dif$p_holm[h3] <- p.adjust(dif$p[h3], "holm")
  t$p_holm <- NA
  cbind(analisis = etiqueta, rbind(t, dif), info_fits(r$fits, r$datos, r$re, r$nivel, r$bayes))
}

if ("a1" %in% que) {
  r <- corre("acceso", FIX, RE_EN, d_en)
  a1 <- tabla(r$fits, r$datos, FOCAL, "A1_acceso_EN_imp", info_fits(r$fits, r$datos, r$re, r$nivel))
  # S1 (casos completos), con LRT e IC de perfil
  s <- corre("acceso", FIX, RE_EN, d_en, ms = 0, re_fijo = r$re)
  s1 <- tabla(s$fits, s$datos, FOCAL, "A1_acceso_EN_S1_completos", info_fits(s$fits, s$datos, s$re, s$nivel))
  dr <- drop1(s$fits[[1]], scope = as.formula(paste("~", paste(FOCAL, collapse = "+"))), test = "Chisq")
  s1$lrt_chi2 <- dr[match(s1$termino, rownames(dr)), "LRT"]
  s1$lrt_p <- dr[match(s1$termino, rownames(dr)), "Pr(Chi)"]
  # El IC de perfil no se puede calcular (el perfil encuentra una desviación 0,04 menor: verosimilitud
  # plana en las varianzas). En su lugar, estabilidad entre optimizadores (allFit) en S1.
  dS1 <- s$datos[[1]]
  fS1 <- glmer(formula(s$fits[[1]]), data = dS1, family = binomial, control = ctrl)
  af <- summary(allFit(fS1, verbose = FALSE))
  opt <- data.frame(optimizador = rownames(af$fixef), af$fixef[, FOCAL, drop = FALSE], loglik = af$llik,
                    avisos = vapply(af$msgs, function(x) if (length(x)) paste(unlist(x), collapse = "; ") else "", ""))
  out(sig(opt), "rq1_a1_optimizadores.csv")
  a1$lrt_chi2 <- NA; a1$lrt_p <- NA
  out(sig(rbind(a1, s1)), "rq1_a1.csv")
  saveRDS(r$fits, "data/processed/rq1/fits_a1.rds")
  cat("A1 hecho:", r$re, "\n")
}

if ("a2" %in% que) {
  r <- corre("acceso", FIX_J, RE_J, o, conjunto = TRUE)
  s <- corre("acceso", FIX_J, RE_J, o, ms = 0, conjunto = TRUE, re_fijo = r$re)
  out(sig(rbind(conjunto_tabla(r, "A2_acceso_conjunto_imp"), conjunto_tabla(s, "A2_acceso_conjunto_S1_completos"))),
      "rq1_a2.csv")
  cat("A2 hecho:", r$re, "bglmer =", r$bayes, "\n")
}

if ("a3" %in% que) {
  d3 <- d_en[d_en$acceso == 1, ]
  r <- corre("prof", FIX, RE_EN, d3)
  s <- corre("prof", FIX, RE_EN, d3, ms = 0, re_fijo = r$re)
  a3 <- rbind(tabla(r$fits, r$datos, FOCAL, "A3_prof_EN_imp", info_fits(r$fits, r$datos, r$re, r$nivel)),
              tabla(s$fits, s$datos, FOCAL, "A3_prof_EN_S1_completos", info_fits(s$fits, s$datos, s$re, s$nivel)))
  oj <- o[o$acceso == 1, ]
  rj <- corre("prof", FIX_J, RE_J, oj, conjunto = TRUE)
  sj <- corre("prof", FIX_J, RE_J, oj, ms = 0, conjunto = TRUE, re_fijo = rj$re)
  aj <- rbind(conjunto_tabla(rj, "A3_prof_conjunto_imp"), conjunto_tabla(sj, "A3_prof_conjunto_S1_completos"))
  out(sig(a3), "rq1_a3.csv"); out(sig(aj), "rq1_a3_conjunto.csv")
  cat("A3 hecho\n")
}

if ("sens" %in% que) {
  res <- list()
  # S2 cognado binario
  r <- corre("acceso", sub("cognado_num", "cog_bin", FIX), RE_EN, d_en)
  res$S2 <- tabla(r$fits, r$datos, sub("cognado_num", "cog_bin", FOCAL), "S2_cognado_binario", info_fits(r$fits, r$datos, r$re, r$nivel))
  # S3 parecido ortográfico
  r <- corre("acceso", sub("cognado_num", "orto_z", FIX), RE_EN, d_en)
  res$S3 <- tabla(r$fits, r$datos, sub("cognado_num", "orto_z", FOCAL), "S3_orto_sim", info_fits(r$fits, r$datos, r$re, r$nivel))
  # S4 + familiaridad
  r <- corre("acceso", paste(FIX, "+ fam_z"), RE_EN, d_en)
  res$S4 <- tabla(r$fits, r$datos, c(FOCAL, "fam_z"), "S4_mas_familiaridad", info_fits(r$fits, r$datos, r$re, r$nivel))
  # S5 curso como factor (sin pendiente aleatoria de curso, que es lineal)
  r <- corre("acceso", sub("curso_c", "curso_f", FIX), c("(1 | concept_id) + (1 | child_id)"), d_en)
  res$S5 <- tabla(r$fits, r$datos, FOCAL[-1], "S5_curso_factor", info_fits(r$fits, r$datos, r$re, r$nivel))
  d1 <- d1_test(r$fits, c("curso_f5", "curso_f6"))   # contraste conjunto del curso (2 gl), D1 de Li et al.
  fila <- res$S5[1, ]; fila[] <- NA; fila$analisis <- "S5_curso_factor"; fila$termino <- "curso_f (2 gl, D1)"
  fila$est <- d1$F; fila$gl <- d1$gl2; fila$p <- d1$p; fila$focal <- TRUE; fila$p_holm <- d1$p
  fila[names(info_fits(r$fits, r$datos, r$re, r$nivel))] <- info_fits(r$fits, r$datos, r$re, r$nivel)
  res$S5 <- rbind(res$S5, fila)
  # S6 VD por hueco
  sl <- rbind(transform(d_en, resp = as.integer(toupper(r1) == "TRUE"), orden2 = 0),
              transform(d_en, resp = as.integer(toupper(r2) == "TRUE"), orden2 = 1))
  r <- corre("resp", paste(FIX, "+ orden2"),
             paste(RE_EN, "+ (1 | child_id:concept_id)"), sl)
  res$S6 <- tabla(r$fits, r$datos, FOCAL, "S6_por_hueco", info_fits(r$fits, r$datos, r$re, r$nivel))
  # S7 solo equivalencia buena
  r <- corre("acceso", sub(" \\+ equiv", "", FIX), RE_EN, d_en[d_en$equivalencia == "buena", ])
  res$S7 <- tabla(r$fits, r$datos, FOCAL, "S7_solo_buena", info_fits(r$fits, r$datos, r$re, r$nivel))
  out(sig(do.call(rbind, res)), "rq1_sens.csv")
  cat("Sensibilidades hechas\n")
}

if ("e" %in% que) {
  fits <- readRDS("data/processed/rq1/fits_a1.rds")
  stopifnot(length(fits) == M, nobs(fits[[1]]) == nrow(d_en))
  # Estructura aleatoria de A1, explícita (la versión anterior perdía el término del concepto; D-033)
  re <- paste0("(", vapply(reformulas::findbars(formula(fits[[1]])), function(b) paste(deparse(b), collapse = ""), ""), ")", collapse = " + ")
  stopifnot(grepl("concept_id", re), grepl("child_id", re))
  e1 <- list()
  for (v in c("aoa_z", "conc_z", "freq_z", "cognado_num")) {
    form <- paste("acceso ~", FIX, "+ curso_c:", v, "+", re)
    datos <- lapply(1:M, function(m) con_aoa(d_en, m))
    fs <- lapply(datos, function(x) ajusta(form, x))
    t <- pool_fits(fs); t <- t[t$termino == paste0("curso_c:", v), ]
    t$avisos <- sum(vapply(fs, problemas, "") != "")
    e1[[v]] <- t
  }
  e1 <- do.call(rbind, e1); e1$p_holm <- p.adjust(e1$p, "holm"); e1$or <- exp(e1$est)
  out(sig(e1), "rq1_e1.csv")
  # E2: interceptos aleatorios del concepto (promedio de las imputaciones)
  b <- sapply(fits, function(f) { x <- ranef(f)$concept_id; setNames(x[, "(Intercept)"], rownames(x)) })
  e2 <- data.frame(concept_id = rownames(b), blup = rowMeans(b))
  e2 <- merge(e2, it[, c("concept_id", "cue_es", "cue_en", "tasa_en", "equivalencia", "cognado")], by = "concept_id")
  e2 <- e2[order(-e2$blup), ]
  e2$grupo <- ""; e2$grupo[1:10] <- "mas_accesible"; e2$grupo[(nrow(e2) - 9):nrow(e2)] <- "menos_accesible"
  out(sig(e2[e2$grupo != "", ]), "rq1_e2.csv")
  cat("Exploratorio hecho\n")
}

if ("diag" %in% que) {
  suppressPackageStartupMessages({library(DHARMa); library(performance)})
  fits <- readRDS("data/processed/rq1/fits_a1.rds"); f <- fits[[1]]
  stopifnot(length(fits) == M, nobs(f) == nrow(d_en))
  cl <- as.data.frame(check_collinearity(f))
  set.seed(SEED)
  sr <- simulateResiduals(f, n = 1000, seed = SEED)
  u <- testUniformity(sr, plot = FALSE); di <- testDispersion(sr, plot = FALSE)
  cc <- it[!is.na(it$es_edad_adquisicion), ]
  rho <- c(cor(cc$es_edad_adquisicion, cc$en_brys_concrecion, method = "spearman"),
           cor(cc$es_edad_adquisicion, cc$zipf_en, method = "spearman"),
           cor(cc$es_edad_adquisicion, cc$cognado_num, method = "spearman"),
           cor(cc$es_edad_adquisicion, cc$en_glasgow_edad_adquisicion, method = "spearman", use = "complete.obs"))
  dg <- data.frame(prueba = c(paste0("VIF_", cl$Term), "DHARMa_uniformidad_KS_p", "DHARMa_dispersion_ratio", "DHARMa_dispersion_p",
                              "rho_aoa_concrecion_84items", "rho_aoa_freq_en_84items", "rho_aoa_cognado_84items", "rho_aoa_es_aoa_glasgow",
                              "es_obs_sin_acceso", "es_ninos_con_alguna_sin_acceso"),
                   valor = c(cl$VIF, u$p.value, unname(di$statistic), di$p.value, rho,
                             sum(o$lang == "es" & o$acceso == 0), length(unique(o$child_id[o$lang == "es" & o$acceso == 0]))))
  writeLines(capture.output(sessionInfo()), "results/tables/rq1_sessioninfo.txt")
  out(sig(dg), "rq1_diag.csv")
  cat("Diagnósticos hechos\n")
}

# ---------- Comprobaciones post hoc pedidas por la revisión tier 2 (D-033); NO confirmatorias ----------
if ("ph" %in% que) {
  fits <- readRDS("data/processed/rq1/fits_a1.rds")
  stopifnot(length(fits) == M, nobs(fits[[1]]) == nrow(d_en))
  re1 <- paste0("(", vapply(reformulas::findbars(formula(fits[[1]])), function(b) paste(deparse(b), collapse = ""), ""), ")", collapse = " + ")
  ph <- list()
  info_simple <- function(fs, ds, re) info_fits(fs, ds, re, NA)
  # PH1: cognado sin ajustar (solo curso) y ajustado solo por edad de adquisición (supresión)
  for (x in list(c("PH1a_cognado_solo_curso", "curso_c + cognado_num"),
                 c("PH1b_cognado_mas_edad_adq", "curso_c + aoa_z + cognado_num"))) {
    ds <- lapply(1:M, function(m) con_aoa(d_en, m))
    fs <- lapply(ds, function(z) ajusta(paste("acceso ~", x[2], "+", re1), z))
    ph[[x[1]]] <- tabla(fs, ds, intersect(FOCAL, strsplit(x[2], " \\+ ")[[1]]), x[1], info_simple(fs, ds, re1))
  }
  # PH2: A1 sin los tres cognados de metalenguaje de aula (Verb, Class, Simple), elegidos tras ver los datos
  meta <- it$concept_id[it$cue_en %in% c("Verb", "Class", "Simple")]; stopifnot(length(meta) == 3)
  ds <- lapply(1:M, function(m) con_aoa(d_en[!d_en$concept_id %in% meta, ], m))
  fs <- lapply(ds, function(z) ajusta(paste("acceso ~", FIX, "+", re1), z))
  ph$PH2 <- tabla(fs, ds, FOCAL, "PH2_sin_verb_class_simple", info_simple(fs, ds, re1))
  # PH3: casos completos con la edad de adquisición inglesa (Glasgow) además de la española
  g <- it[, c("concept_id", "en_glasgow_edad_adquisicion")]
  g$glas_z <- (g$en_glasgow_edad_adquisicion - mean(g$en_glasgow_edad_adquisicion, na.rm = TRUE)) / sd(g$en_glasgow_edad_adquisicion, na.rm = TRUE)
  d3 <- merge(con_aoa(d_en, 0), g[, c("concept_id", "glas_z")], by = "concept_id"); d3 <- d3[!is.na(d3$glas_z), ]
  f3 <- ajusta(paste("acceso ~", FIX, "+ glas_z +", re1), d3)
  ph$PH3 <- tabla(list(f3), list(d3), c(FOCAL, "glas_z"), "PH3_mas_edad_adq_glasgow_completos", info_simple(list(f3), list(d3), re1))
  # PH4: [NOMBRE] cuenta como sin respuesta
  rl <- read.csv("data/processed/responses_long.csv", stringsAsFactors = FALSE)
  lg <- function(x) toupper(as.character(x)) == "TRUE"
  if (Sys.getenv("RQ1_CODIFICACION", "final") == "final") {   # D-052: misma definición que 10_rq1_datos.R
    q <- read.csv("data/processed/rq2/rq2_obs.csv", stringsAsFactors = FALSE)
    rl <- merge(rl, q[, c("child_id", "lang", "concept_id", "resp_order", "estado_lexico")],
                by = c("child_id", "lang", "concept_id", "resp_order"), all.x = TRUE)
    rl$ok <- !lg(rl$is_missing) & !(rl$estado_lexico %in% c("no_palabra", "derivacion_inventada", "otra_lengua")) &
      !lg(rl$is_name_masked)
  } else {
    rl$ok <- !lg(rl$is_missing) & !lg(rl$is_red) & !lg(rl$is_name_masked)
  }
  a4 <- aggregate(ok ~ child_id + concept_id + lang, data = rl, FUN = any)
  d4 <- merge(d_en, a4[a4$lang == "en", c("child_id", "concept_id", "ok")], by = c("child_id", "concept_id"))
  stopifnot(nrow(d4) == nrow(d_en)); d4$acceso <- as.integer(d4$ok)
  d4 <- d4[order(d4$child_id, d4$concept_id), ]
  ds <- lapply(1:M, function(m) con_aoa(d4, m))
  fs <- lapply(ds, function(z) ajusta(paste("acceso ~", FIX, "+", re1), z))
  ph$PH4 <- tabla(fs, ds, FOCAL, "PH4_nombre_sin_respuesta", info_simple(fs, ds, re1))
  tab <- do.call(rbind, lapply(ph, function(x) x[, intersect(names(x), names(ph[[1]]))]))
  out(sig(tab), "rq1_posthoc.csv")
  # PH5: efecto marginal medio de la frecuencia por curso, con el modelo de E1 (curso × frecuencia)
  ds <- lapply(1:M, function(m) con_aoa(d_en, m))
  fs <- lapply(ds, function(z) ajusta(paste("acceso ~", FIX, "+ curso_c:freq_z +", re1), z))
  pc <- data.frame(variable = "freq_z", curso = c(4, 5, 6))
  pc$ame_pp <- sapply(pc$curso, function(cu) mean(mapply(function(f, d) {
    dd <- d[d$grade == cu, ]; d1 <- dd; d0 <- dd
    d1$freq_z <- dd$freq_z + 0.5; d0$freq_z <- dd$freq_z - 0.5
    100 * mean(predict(f, d1, type = "response") - predict(f, d0, type = "response"))
  }, fs, ds)))
  pc$or_por_de <- sapply(pc$curso, function(cu) exp(mean(sapply(fs, function(f) fixef(f)["freq_z"] + (cu - 5) * fixef(f)["curso_c:freq_z"]))))
  pc$acceso_bruto <- as.numeric(tapply(d_en$acceso, d_en$grade, mean)[as.character(pc$curso)])
  out(sig(pc), "rq1_ph5_frecuencia_por_curso.csv")
  cat("Post hoc hecho\n")
}
