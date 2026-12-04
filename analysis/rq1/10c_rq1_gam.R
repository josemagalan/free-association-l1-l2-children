# RQ1 · PH6: comprobación de linealidad con un GAMM (mgcv). Post hoc, NO confirmatoria (D-034).
# Pregunta: ¿la forma lineal en logit de A1 (edad de adquisición, concreción, frecuencia) y la interacción
# lineal curso × frecuencia de E1 ocultan curvatura? No sustituye a A1 ni a E1: solo los comprueba.
# Datos: inglés, casos completos (84 ítems con edad de adquisición observada, como S1 y PH3).
# Estructura aleatoria: (1 | concepto) + (0 + curso | concepto) + (1 | niño), sin correlación (mgcv "re");
# A1 usa la versión con correlación. Todos los modelos con method = "ML" para poder compararlos.
# Uso: Rscript analysis/rq1/10c_rq1_gam.R   (desde la raíz; requiere 10_rq1_datos.R)
# Salida: results/tables/rq1_ph6_gam.csv
suppressPackageStartupMessages(library(mgcv))
dir.create("results/tables", recursive = TRUE, showWarnings = FALSE)

o <- read.csv("data/processed/rq1/rq1_obs.csv", stringsAsFactors = FALSE)
it <- read.csv("data/processed/rq1/rq1_items.csv", stringsAsFactors = FALSE)
o <- merge(o, it[, c("concept_id", "equivalencia", "pos_prevista", "cognado_num", "aoa_z", "conc_z", "freq_en_z")],
           by = "concept_id")
d <- o[o$lang == "en" & !is.na(o$aoa_z), ]
d$freq_z <- d$freq_en_z
d$equiv <- factor(d$equivalencia, levels = c("buena", "dudosa", "no_equivalente"))
d$cat <- factor(d$pos_prevista, levels = c("sustantivo", "verbo", "adjetivo"))
d$curso_f <- factor(d$grade)
d$concept_id <- factor(d$concept_id); d$child_id <- factor(d$child_id)
d <- d[order(d$child_id, d$concept_id), ]
stopifnot(length(unique(d$concept_id)) == 84, length(unique(d$child_id)) == 58)

K <- 5
RE <- "s(concept_id, bs = 're') + s(concept_id, curso_c, bs = 're') + s(child_id, bs = 're')"
ajusta <- function(fix) gam(as.formula(paste("acceso ~", fix, "+", RE)), data = d, family = binomial, method = "ML")
CONT <- c("aoa_z", "conc_z", "freq_z")
BASE <- c("curso_c", CONT, "cognado_num", "equiv", "cat")
fx <- function(v) paste(v, collapse = " + ")
# Sin contraste de razón de verosimilitudes: con edf ≈ 1 la diferencia de gl es casi 0 y la p no tiene sentido.
# Se informa edf (1 = recta) y ΔAIC (> 0: el suavizado no mejora el ajuste).
fila <- function(comprobacion, termino, m0, m1, sm = NULL) {
  s <- if (!is.null(sm)) summary(m1)$s.table[sm, ] else c(NA, NA, NA, NA)
  data.frame(comprobacion = comprobacion, termino = termino, edf = s[1], ref_df = s[2], chi2 = s[3], p_suavizado = s[4],
             aic_lineal = AIC(m0), aic_gam = AIC(m1), delta_aic = AIC(m1) - AIC(m0),
             n_obs = nrow(d), n_items = nlevels(d$concept_id), n_ninos = nlevels(d$child_id))
}

# Referencia lineal (equivale a S1 con efectos aleatorios sin correlación)
m_lin <- ajusta(fx(BASE))
res <- list()
# (a) Cada predictor continuo, de uno en uno, como suavizado
for (v in CONT) {
  m_v <- ajusta(fx(c(setdiff(BASE, v), sprintf("s(%s, k = %d)", v, K))))
  res[[v]] <- fila("a_un_predictor", v, m_lin, m_v, sprintf("s(%s)", v))
}
# (b) Los tres a la vez
m_all <- ajusta(fx(c(setdiff(BASE, CONT), sprintf("s(%s, k = %d)", CONT, K))))
res$todos <- fila("b_tres_a_la_vez", "aoa_z + conc_z + freq_z", m_lin, m_all)
for (v in CONT) {
  s <- summary(m_all)$s.table[sprintf("s(%s)", v), ]
  res[[paste0("todos_", v)]] <- transform(res$todos, termino = v, edf = s[1], ref_df = s[2], chi2 = s[3], p_suavizado = s[4])
}
# (c) E1: frecuencia por curso. Lineal (curso como factor × frecuencia) frente a un suavizado por curso
base_c <- c("curso_f", "aoa_z", "conc_z", "cognado_num", "equiv", "cat")
m_e1_lin <- ajusta(fx(c(base_c, "freq_z", "curso_f:freq_z")))
m_e1_gam <- ajusta(fx(c(base_c, sprintf("s(freq_z, by = curso_f, k = %d)", K))))
for (g in levels(d$curso_f)) {
  s <- summary(m_e1_gam)$s.table[sprintf("s(freq_z):curso_f%s", g), ]
  r <- fila("c_frecuencia_por_curso", paste0("freq_z, curso ", g), m_e1_lin, m_e1_gam)
  r$edf <- s[1]; r$ref_df <- s[2]; r$chi2 <- s[3]; r$p_suavizado <- s[4]
  res[[paste0("e1_", g)]] <- r
}
tab <- do.call(rbind, res); rownames(tab) <- NULL
# Comprobación: el modelo lineal de referencia reproduce S1 (OR del curso y de la edad de adquisición)
or_ref <- exp(coef(m_lin)[c("curso_c", "aoa_z", "conc_z", "freq_z", "cognado_num")])
tab$or_referencia_lineal <- NA
tab <- rbind(tab, data.frame(comprobacion = "ref_lineal_OR", termino = names(or_ref), edf = NA, ref_df = NA, chi2 = NA,
                             p_suavizado = NA, aic_lineal = AIC(m_lin), aic_gam = NA, delta_aic = NA,
                             n_obs = nrow(d), n_items = nlevels(d$concept_id), n_ninos = nlevels(d$child_id),
                             or_referencia_lineal = unname(or_ref)))
tab$software <- sprintf("%s; mgcv %s", sub(" \\(.*", "", R.version.string), packageVersion("mgcv"))
for (k in names(tab)) if (is.numeric(tab[[k]])) tab[[k]] <- signif(tab[[k]], 6)
write.csv(tab, "results/tables/rq1_ph6_gam.csv", row.names = FALSE)
cat(sprintf("mgcv %s\n", packageVersion("mgcv")))
print(tab[, c("comprobacion", "termino", "edf", "p_suavizado", "delta_aic", "or_referencia_lineal")])
