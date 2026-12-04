# RQ1 · PH8 (POST HOC, pedido por la revisión del manuscrito, D-053): ¿cuánta variación entre ítems
# explican los predictores del ítem en A1? Se compara la varianza del intercepto aleatorio de concepto
# (en 5º, curso centrado) del modelo A1 con la del mismo modelo sin predictores del ítem (solo curso),
# con la misma estructura aleatoria. Se promedia sobre las 20 imputaciones. Además, R² marginal y
# condicional en la escala latente (Nakagawa y Schielzeth; varianza residual logística pi^2/3).
# Uso: Rscript analysis/rq1/10f_rq1_varianza_items.R   (tras 10_rq1_datos.R y 10_rq1_modelos.R a1)
# Salida: results/tables/rq1_ph8_varianza_items.csv
suppressPackageStartupMessages({library(lme4)})
M <- 20
ctrl <- glmerControl(optimizer = "bobyqa", optCtrl = list(maxfun = 2e5))
o <- read.csv("data/processed/rq1/rq1_obs.csv", stringsAsFactors = FALSE)
it <- read.csv("data/processed/rq1/rq1_items.csv", stringsAsFactors = FALSE)
imp <- read.csv("data/processed/rq1/rq1_aoa_imp.csv", stringsAsFactors = FALSE)
o <- merge(o, it[, c("concept_id", "equivalencia", "pos_prevista", "cognado_num", "conc_z", "freq_en_z")],
           by = "concept_id")
d <- o[o$lang == "en", ]
d$equiv <- factor(d$equivalencia, levels = c("buena", "dudosa", "no_equivalente"))
d$cat <- factor(d$pos_prevista, levels = c("sustantivo", "verbo", "adjetivo"))
d$freq_z <- d$freq_en_z
d <- d[order(d$child_id, d$concept_id), ]
fits <- readRDS("data/processed/rq1/fits_a1.rds")
stopifnot(length(fits) == M, nobs(fits[[1]]) == nrow(d))
re <- paste0("(", vapply(reformulas::findbars(formula(fits[[1]])), function(b) paste(deparse(b), collapse = ""), ""),
             ")", collapse = " + ")

vc_con <- function(f) { v <- as.data.frame(VarCorr(f)); v$vcov[v$grp == "concept_id" & v$var1 == "(Intercept)" & is.na(v$var2)] }
vc_kid <- function(f) { v <- as.data.frame(VarCorr(f)); v$vcov[v$grp == "child_id" & v$var1 == "(Intercept)" & is.na(v$var2)] }
r2 <- function(f) {
  vf <- var(as.vector(model.matrix(f) %*% fixef(f)))
  vr <- sum(sapply(VarCorr(f), function(x) {               # varianza aleatoria media sobre las observaciones
    Z <- model.matrix(f)[, colnames(x), drop = FALSE]
    mean(rowSums((Z %*% x) * Z))
  }))
  c(marginal = vf / (vf + vr + pi^2 / 3), condicional = (vf + vr) / (vf + vr + pi^2 / 3))
}

# Modelo nulo de ítem: solo curso (no depende de la imputación)
f0 <- glmer(as.formula(paste("acceso ~ curso_c +", re)), d, family = binomial, control = ctrl)
v0 <- vc_con(f0)
v1 <- sapply(fits, vc_con)
r2a <- rowMeans(sapply(fits, r2))
res <- data.frame(
  modelo = c("solo curso", "A1 (curso + predictores del ítem + controles)"),
  estructura = re,
  var_intercepto_concepto = c(v0, mean(v1)),
  var_intercepto_nino = c(vc_kid(f0), mean(sapply(fits, vc_kid))),
  reduccion_var_concepto = c(NA, 1 - mean(v1) / v0),
  r2_marginal = c(r2(f0)["marginal"], r2a["marginal"]),
  r2_condicional = c(r2(f0)["condicional"], r2a["condicional"]),
  avisos = c(paste(f0@optinfo$conv$lme4$messages, collapse = "; "), ""))
write.csv(res, "results/tables/rq1_ph8_varianza_items.csv", row.names = FALSE)
print(res)
