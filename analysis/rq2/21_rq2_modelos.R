# RQ2 · Tipo de asociación por lengua y curso (SAP: docs/analysis-plans/rq2.md, D-049).
# Exploratorio planificado; v2 tras la revisión tier 2 (D-050): D-013/D-018 aplicadas, S6-S7, marginales,
# predichos condicionales reetiquetados y análisis exploratorios post hoc (modo expl).
# Requiere: analysis/rq2/20_rq2_datos.py. Orden: desc, prin (escribe rq2_estructura.csv), sens, marg, expl.
# Uso (desde la raíz): Rscript analysis/rq2/21_rq2_modelos.R [desc] [prin] [sens] [marg] [expl] [sens9]
# sens9 (POST HOC, D-054): S9 solo con los 77 pares de equivalencia buena; no se ejecuta por defecto.
# Salidas: results/tables/rq2_*.csv, results/tables/rq2_sessioninfo_<modo>.txt (la figura, en fig_rq2_tipo.py; D-055)
suppressPackageStartupMessages({library(lme4); library(ggplot2)})
args <- commandArgs(TRUE)
que <- if (length(args)) args else c("desc", "prin", "sens", "marg", "expl")
SEED <- 20261202
ctrl <- glmerControl(optimizer = "bobyqa", optCtrl = list(maxfun = 2e5))
dir.create("results/tables", recursive = TRUE, showWarnings = FALSE)
dir.create("results/figures", recursive = TRUE, showWarnings = FALSE)
out <- function(x, f) write.csv(x, file.path("results/tables", f), row.names = FALSE)
sig <- function(d) { for (k in names(d)) if (is.numeric(d[[k]])) d[[k]] <- signif(d[[k]], 6); d }

# ---------- datos ----------
o <- read.csv("data/processed/rq2/rq2_obs.csv", stringsAsFactors = FALSE)
stopifnot(nrow(o) == 8267, length(unique(o$child_id)) == 58)
o$lengua <- factor(o$lang, levels = c("es", "en"))
o$en <- as.numeric(o$lang == "en")
o$es <- as.numeric(o$lang == "es")
o$curso_c <- o$grade - 5
o$cat <- factor(o$pos_prevista, levels = c("sustantivo", "verbo", "adjetivo"))

# Variables de resultado. S2: en los pares no unánimes, la mayoría LLM (si la hay) en lugar de la decisión humana.
# D-013/D-018: fuera de RQ2 las no interpretables, las palabras de la otra lengua y las derivaciones inventadas
EXCL <- c("no_palabra", "otra_lengua", "derivacion_inventada")
prep <- function(d, s2 = FALSE, incl_np = FALSE, s7 = FALSE) {
  d$n1 <- d$sig_n1; d$fo <- d$forma; d$lx <- d$estado_lexico
  if (s2) {
    usa <- function(h, m) ifelse(d$unanime_llm == 0 & m != "" & !is.na(m), m, h)
    d$n1 <- usa(d$sig_n1, d$may_sig_n1); d$fo <- usa(d$forma, d$may_forma)
    d$lx <- usa(d$estado_lexico, d$may_estado_lexico)
  }
  if (s7) d$n1 <- ifelse(d$genericas == 1 & d$may_sig_n1 != "", d$may_sig_n1, d$n1)   # sin la regla de genéricos
  if (!incl_np) d <- d[!(d$lx %in% EXCL), ]
  d$y_otr <- as.numeric(d$n1 == "OTR")
  d$y_par <- ifelse(d$n1 %in% c("PAR", "SIN"), as.numeric(d$n1 == "PAR"), NA)
  d$y_forma <- as.numeric(d$fo != "ninguna")
  d
}
RES <- c(A1 = "y_otr", A2 = "y_par", A3 = "y_forma")
NOM <- c(A1 = "Sin relación (OTR)", A2 = "Paradigmática (PAR | PAR o SIN)", A3 = "Relación de forma")
RE <- c(corr = "(1 + en | concept_id) + (1 + en | child_id)",
        sincorr = "(0 + es | concept_id) + (0 + en | concept_id) + (0 + es | child_id) + (0 + en | child_id)",
        interceptos = "(1 | concept_id) + (1 | child_id)")

problemas <- function(f) {
  msg <- c(f@optinfo$conv$lme4$messages, if (isSingular(f)) "singular")
  if (length(msg)) paste(msg, collapse = "; ") else ""
}
ajusta <- function(y, fix, re, d) {
  d <- d[!is.na(d[[y]]), ]
  glmer(as.formula(paste(y, "~", fix, "+", re)), d, family = binomial, control = ctrl)
}
FULL <- "lengua * curso_c + cat"

# Estimandos del modelo completo: lengua (EN-ES en 5º), pendiente del curso en ES y en EN, interacción
estimandos <- function(f) {
  b <- fixef(f); V <- as.matrix(vcov(f))
  L <- list(lengua_EN_vs_ES = c(lenguaen = 1),
            curso_ES = c(curso_c = 1),
            curso_EN = c(curso_c = 1, `lenguaen:curso_c` = 1),
            lengua_x_curso = c(`lenguaen:curso_c` = 1),
            cat_verbo = c(catverbo = 1), cat_adjetivo = c(catadjetivo = 1))
  res <- lapply(names(L), function(r) {
    w <- setNames(rep(0, length(b)), names(b)); stopifnot(all(names(L[[r]]) %in% names(b)))
    w[names(L[[r]])] <- L[[r]]
    est <- sum(w * b); se <- sqrt(as.numeric(t(w) %*% V %*% w))
    data.frame(termino = r, log_or = est, se = se, or = exp(est), ic_inf = exp(est - 1.96 * se),
               ic_sup = exp(est + 1.96 * se), p_wald = 2 * pnorm(-abs(est / se)))
  })
  do.call(rbind, res)
}
# Probabilidad CONDICIONAL (efectos fijos, sustantivo, niño y concepto con efecto aleatorio 0) por lengua y curso.
# No es una proporción observada ni marginal: para eso, modo marg.
predichos <- function(f) {
  nd <- expand.grid(lengua = factor(c("es", "en"), levels = c("es", "en")), curso_c = -1:1,
                    cat = factor("sustantivo", levels = levels(o$cat)))
  X <- model.matrix(~ lengua * curso_c + cat, nd)
  eta <- as.numeric(X %*% fixef(f)); se <- sqrt(rowSums((X %*% as.matrix(vcov(f))) * X))
  data.frame(tipo = "condicional: sustantivo, efectos aleatorios en 0", lengua = nd$lengua, curso = nd$curso_c + 5, p = plogis(eta),
             ic_inf = plogis(eta - 1.96 * se), ic_sup = plogis(eta + 1.96 * se))
}

# ---------- descriptivos (A4 y tablas de A1-A3) ----------
if ("desc" %in% que) {
  d <- o
  tab <- function(var, dd = d) {
    t <- as.data.frame(table(lengua = dd$lang, curso = dd$grade, valor = dd[[var]]))
    n <- aggregate(Freq ~ lengua + curso, t, sum); names(n)[3] <- "n"
    t <- merge(t, n); t$prop <- t$Freq / t$n; names(t)[names(t) == "Freq"] <- "frec"
    t$dimension <- var; t[order(t$lengua, t$curso, t$valor), c("dimension", "lengua", "curso", "valor", "frec", "n", "prop")]
  }
  interp <- d[!(d$estado_lexico %in% EXCL), ]
  desc <- rbind(tab("sig_n1", interp), tab("sig_n2", interp), tab("forma", interp),
                tab("estado_lexico"), tab("interlingue"))
  out(sig(desc), "rq2_descriptivos.csv")
  # por niño (media de proporciones; cada niño pesa igual)
  interp$otr <- as.numeric(interp$sig_n1 == "OTR"); interp$par <- as.numeric(interp$sig_n1 == "PAR")
  interp$sin <- as.numeric(interp$sig_n1 == "SIN"); interp$forma_rel <- as.numeric(interp$forma != "ninguna")
  pn <- aggregate(cbind(otr, par, sin, forma_rel) ~ child_id + lang + grade, interp, mean)
  pn2 <- aggregate(cbind(otr, par, sin, forma_rel) ~ lang + grade, pn, function(x) c(media = mean(x), de = sd(x)))
  pn2 <- do.call(data.frame, pn2); out(sig(pn2), "rq2_descriptivos_por_nino.csv")
  # Figura 3 del manuscrito: desde D-055 la genera analysis/manuscrito/fig_rq2_tipo.py a partir de rq2_descriptivos.csv
  cat("descriptivos: OK\n")
}

# ---------- análisis principal ----------
if ("prin" %in% que) {
  d <- prep(o)
  est <- list(); lrt <- list(); pred <- list(); estr <- list()
  for (a in names(RES)) {
    y <- RES[[a]]
    for (nivel in names(RE)) {
      f <- ajusta(y, FULL, RE[[nivel]], d); pb <- problemas(f)
      if (pb == "") break
    }
    estr[[a]] <- data.frame(resultado = a, estructura = nivel, problemas = pb, n = nobs(f))
    fa <- ajusta(y, "lengua + curso_c + cat", RE[[nivel]], d)
    f0 <- ajusta(y, "curso_c + cat", RE[[nivel]], d)
    t1 <- anova(fa, f); t2 <- anova(f0, fa)
    lrt[[a]] <- data.frame(resultado = a, contraste = c("lengua_x_curso", "lengua"),
                           chisq = c(t1$Chisq[2], t2$Chisq[2]), gl = c(t1$Df[2], t2$Df[2]),
                           p = c(t1$`Pr(>Chisq)`[2], t2$`Pr(>Chisq)`[2]),
                           problemas_reducidos = c(problemas(fa), problemas(f0)))
    est[[a]] <- cbind(resultado = a, estimandos(f))
    pred[[a]] <- cbind(resultado = a, predichos(f))
    saveRDS(f, sprintf("data/processed/rq2/fit_%s.rds", a))
    cat(a, nivel, pb, "\n")
  }
  lrt <- do.call(rbind, lrt)
  lrt$p_holm <- ave(lrt$p, lrt$contraste, FUN = function(p) p.adjust(p, "holm"))
  out(sig(do.call(rbind, estr)), "rq2_estructura.csv")
  out(sig(lrt), "rq2_lrt.csv")
  out(sig(do.call(rbind, est)), "rq2_estimandos.csv")
  out(sig(do.call(rbind, pred)), "rq2_predichos_condicionales.csv")
}

# ---------- sensibilidades ----------
if ("sens" %in% que) {
  if (!file.exists("results/tables/rq2_estructura.csv")) stop("Ejecuta antes el modo prin (escribe rq2_estructura.csv)")
  estr <- read.csv("results/tables/rq2_estructura.csv", stringsAsFactors = FALSE)
  base <- prep(o)
  S <- list(S1 = base[base$unanime_llm == 1, ],
            S2 = prep(o, s2 = TRUE),
            S3 = base[base$resp_order == 1, ],
            S4 = base[!(base$lx %in% c("repeticion", "nombre")), ],
            S5 = prep(o, incl_np = TRUE),
            S6 = base,
            S7 = prep(o, s7 = TRUE))
  res <- list()
  for (s in names(S)) for (a in names(RES)) {
    if (s == "S5" && a != "A1") next
    nivel <- estr$estructura[estr$resultado == a]
    if (s == "S7" && a == "A3") next          # la regla de genéricos solo toca n1 y n2
    re <- if (s == "S6") paste(RE[[nivel]], "+ (1 | child_id:concept_id)") else RE[[nivel]]   # S6: efecto de ensayo
    f <- ajusta(RES[[a]], FULL, re, S[[s]])
    res[[paste(s, a)]] <- cbind(sensibilidad = s, resultado = a, n = nobs(f), problemas = problemas(f), estimandos(f))
    cat(s, a, problemas(f), "\n")
  }
  out(sig(do.call(rbind, res)), "rq2_sensibilidades.csv")
}
# ---------- probabilidades marginales (v2) ----------
if ("marg" %in% que) {
  if (!all(file.exists(sprintf("data/processed/rq2/fit_%s.rds", names(RES))))) stop("Ejecuta antes el modo prin (guarda los ajustes)")
  d <- prep(o); set.seed(SEED)
  items <- unique(d[, c("concept_id", "pos_prevista")]); ninos <- unique(d[, c("child_id", "grade")])
  od <- function(p) p / (1 - p)
  res <- list()
  for (a in names(RES)) {
    y <- RES[[a]]; dd <- d[!is.na(d[[y]]), ]
    f <- readRDS(sprintf("data/processed/rq2/fit_%s.rds", a)); b <- fixef(f); vc <- VarCorr(f)
    obs <- aggregate(dd[[y]], list(lengua = dd$lang, curso = dd$grade), mean)
    obs_t <- aggregate(dd[[y]], list(lengua = dd$lang), mean); obs_t$curso <- "todos"
    # (1) observada; (2) marginal por simulación de niños y conceptos nuevos (N(0, Sigma)), con el reparto de categorías de los ítems
    n <- 20000
    zc <- MASS::mvrnorm(n, c(0, 0), vc$concept_id); zn <- MASS::mvrnorm(n, c(0, 0), vc$child_id)
    cats <- sample(items$pos_prevista, n, replace = TRUE)
    marg <- expand.grid(lengua = c("es", "en"), curso = 4:6, stringsAsFactors = FALSE)
    marg$p <- mapply(function(l, g) {
      e <- as.numeric(l == "en"); cc <- g - 5
      mean(plogis(b["(Intercept)"] + b["lenguaen"] * e + b["curso_c"] * cc + b["lenguaen:curso_c"] * e * cc +
                    b["catverbo"] * (cats == "verbo") + b["catadjetivo"] * (cats == "adjetivo") +
                    zc[, 1] + zc[, 2] * e + zn[, 1] + zn[, 2] * e))
    }, marg$lengua, marg$curso)
    mt <- tapply(marg$p, marg$lengua, mean)
    res[[a]] <- rbind(
      data.frame(resultado = a, tipo = "observada", lengua = c(obs$lengua, obs_t$lengua),
                 curso = c(as.character(obs$curso), obs_t$curso), p = c(obs$x, obs_t$x)),
      data.frame(resultado = a, tipo = "marginal_modelo", lengua = c(marg$lengua, names(mt)),
                 curso = c(as.character(marg$curso), rep("todos", 2)), p = c(marg$p, mt)))
    res[[paste(a, "or")]] <- data.frame(resultado = a, tipo = c("razon_marginal_EN_ES", "or_marginal_EN_ES", "or_condicional_EN_ES"),
                                        lengua = "en/es", curso = "todos",
                                        p = c(mt["en"] / mt["es"], od(mt["en"]) / od(mt["es"]), exp(b["lenguaen"])))
  }
  out(sig(do.call(rbind, res)), "rq2_marginales.csv")
  cat("marginales: OK\n")
}

# ---------- exploratorios post hoc (v2; tras la revisión tier 2, sin contraste confirmatorio) ----------
if ("expl" %in% que) {
  d <- prep(o)
  tc <- unique(d[, c("concept_id", "tasa_en")]); d$tasa_en_z <- (d$tasa_en - mean(tc$tasa_en)) / sd(tc$tasa_en)
  d$y_fono <- as.numeric(d$fo == "fonologica_ortografica"); d$y_morfo <- as.numeric(d$fo == "morfologica")
  d$curso_f <- factor(d$grade)
  est <- function(f, terms) {
    b <- fixef(f); se <- sqrt(diag(as.matrix(vcov(f)))); k <- intersect(terms, names(b))
    data.frame(termino = k, or = exp(b[k]), ic_inf = exp(b[k] - 1.96 * se[k]), ic_sup = exp(b[k] + 1.96 * se[k]),
               p_wald = 2 * pnorm(-abs(b[k] / se[k])), problemas = problemas(f))
  }
  RI <- "(1 | concept_id) + (1 | child_id)"   # estructura sencilla, igual en todos los exploratorios
  E <- list()
  for (a in c("A1", "A2")) {
    E[[paste("E1", a)]] <- cbind(analisis = "E1 lengua x tasa de respuesta en inglés del concepto (z)", resultado = a,
      est(ajusta(RES[[a]], paste(FULL, "+ lengua * tasa_en_z"), RE[["corr"]], d), c("lenguaen", "tasa_en_z", "lenguaen:tasa_en_z")))
    E[[paste("E2", a)]] <- cbind(analisis = "E2 lengua x polisemia del estímulo inglés", resultado = a,
      est(ajusta(RES[[a]], paste(FULL, "+ lengua * polisemia_en"), RE[["corr"]], d), c("lenguaen", "polisemia_en", "lenguaen:polisemia_en")))
  }
  E[["E3 fono"]] <- cbind(analisis = "E3 forma fonológico-ortográfica", resultado = "A3b",
    est(ajusta("y_fono", FULL, RI, d), c("lenguaen", "curso_c", "lenguaen:curso_c")))
  E[["E3 morfo"]] <- cbind(analisis = "E3 forma morfológica", resultado = "A3c",
    est(ajusta("y_morfo", FULL, RI, d), c("lenguaen", "curso_c", "lenguaen:curso_c")))
  for (l in c("es", "en")) {
    dl <- d[d$lang == l, ]
    E[[paste("E4", l)]] <- cbind(analisis = paste("E4 curso como factor (4º referencia), solo", l), resultado = "A1",
      est(ajusta("y_otr", "curso_f + cat", RI, dl), c("curso_f5", "curso_f6")))
  }
  out(sig(do.call(rbind, E)), "rq2_exploratorios.csv")
  cat("exploratorios: OK\n")
}
# ---------- S9 post hoc (D-054): solo pares de equivalencia buena ----------
if ("sens9" %in% que) {
  if (!file.exists("results/tables/rq2_estructura.csv")) stop("Ejecuta antes el modo prin (escribe rq2_estructura.csv)")
  estr <- read.csv("results/tables/rq2_estructura.csv", stringsAsFactors = FALSE)
  it <- read.csv("data/processed/items.csv", stringsAsFactors = FALSE)
  base <- prep(o)
  base$equivalencia <- it$equivalencia[match(base$concept_id, it$concept_id)]
  stopifnot(!anyNA(base$equivalencia))
  # Control del entorno: el modelo principal de A1 debe reproducir rq2_estimandos.csv
  ref <- read.csv("results/tables/rq2_estimandos.csv", stringsAsFactors = FALSE)
  f0 <- ajusta("y_otr", FULL, RE[[estr$estructura[estr$resultado == "A1"]]], base)
  e0 <- estimandos(f0); r0 <- ref[ref$resultado == "A1", ]
  stopifnot(nobs(f0) == 8207, max(abs(e0$log_or - r0$log_or[match(e0$termino, r0$termino)])) < 1e-4)
  b9 <- base[base$equivalencia == "buena", ]
  res <- list()
  for (a in names(RES)) {
    f <- ajusta(RES[[a]], FULL, RE[[estr$estructura[estr$resultado == a]]], b9)
    res[[a]] <- cbind(sensibilidad = "S9", resultado = a, n = nobs(f), n_conceptos = length(unique(b9$concept_id)),
                      problemas = problemas(f), estimandos(f))
    cat("S9", a, nobs(f), problemas(f), "\n")
  }
  out(sig(do.call(rbind, res)), "rq2_sens_buenas.csv")
}
for (m in intersect(que, c("desc", "prin", "sens", "marg", "expl", "sens9")))
  writeLines(capture.output(sessionInfo()), sprintf("results/tables/rq2_sessioninfo_%s.txt", m))
