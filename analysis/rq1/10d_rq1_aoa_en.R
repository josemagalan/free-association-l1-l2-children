# RQ1 · PH7: ¿resisten los resultados de A1 con la edad de adquisición INGLESA en lugar de la española? (D-045)
# Post hoc, NO confirmatorio. Pregunta de Uxue y Paz (17-nov). Amplía PH3, que solo añadía Glasgow a la española.
# Uso: Rscript analysis/rq1/10d_rq1_aoa_en.R   (desde la raíz del repositorio)
# Requiere: 10_rq1_datos.R; data/external/normas_en/kuperman2012_aoa_estimulos_en.tsv
# Salidas: results/tables/rq1_ph7_aoa_en.csv, rq1_ph7_aoa_en_comparacion.csv
#
# Reutiliza las funciones y los datos de 10_rq1_modelos.R sin ejecutar ninguno de sus bloques.
commandArgs <- function(trailingOnly = FALSE) "solo_funciones"
source("analysis/rq1/10_rq1_modelos.R")
rm(commandArgs)
suppressPackageStartupMessages(library(mice))

# ---------- normas inglesas ----------
k <- read.delim("data/external/normas_en/kuperman2012_aoa_estimulos_en.tsv", stringsAsFactors = FALSE)
stopifnot(nrow(k) == 95, !anyNA(k$kup_aoa), all(k$concept_id %in% it$concept_id),
          all(tolower(k$cue_en) == k$kup_word))
z <- function(x) (x - mean(x, na.rm = TRUE)) / sd(x, na.rm = TRUE)
it$kup_z <- z(k$kup_aoa[match(it$concept_id, k$concept_id)])        # 95/95 ítems: sin imputación
it$glas_z <- z(it$en_glasgow_edad_adquisicion)                      # 73/95 ítems
glas_m <- mean(it$en_glasgow_edad_adquisicion, na.rm = TRUE); glas_s <- sd(it$en_glasgow_edad_adquisicion, na.rm = TRUE)

# ---------- reimputación idéntica a 10_rq1_datos.R, guardando también Glasgow ----------
imp_df <- data.frame(
  aoa = it$es_edad_adquisicion, aoa_glasgow = it$en_glasgow_edad_adquisicion,
  conc = it$en_brys_concrecion, fam_gpt = it$gpt_familiaridad,
  zipf_es = it$zipf_es, zipf_en = it$zipf_en, cognado = it$cognado_num,
  pos = factor(it$pos_prevista), tasa_en = it$tasa_en, tasa_es = it$tasa_es)
meth <- make.method(imp_df); meth[] <- ""; meth[c("aoa", "aoa_glasgow")] <- "pmm"
mi <- mice(imp_df, m = 20, maxit = 20, method = meth, seed = 20261106, printFlag = FALSE)
glas_imp <- do.call(rbind, lapply(1:M, function(m) {
  d <- complete(mi, m)
  data.frame(concept_id = it$concept_id, imp = m, aoa = d$aoa, glas_z = (d$aoa_glasgow - glas_m) / glas_s)
}))
# Comprobación: la edad de adquisición española reimputada coincide con la de A1
chk <- merge(glas_imp, imp, by = c("concept_id", "imp"))
stopifnot(nrow(chk) == 95 * M, max(abs(chk$aoa.x - chk$aoa.y)) < 1e-9)
cat("Reimputación idéntica a la de A1: OK\n")

# ---------- datos ----------
d_en$kup_z <- it$kup_z[match(d_en$concept_id, it$concept_id)]
d_en$glas_obs <- it$glas_z[match(d_en$concept_id, it$concept_id)]
con_norma <- function(d, norma) { d$aoa_z <- d[[norma]]; d[!is.na(d$aoa_z), ] }
meta <- it$concept_id[it$cue_en %in% c("Verb", "Class", "Simple")]; stopifnot(length(meta) == 3)
RE <- RE_EN[1]                                    # estructura de A1: (1 + curso_c | concept_id) + (1 | child_id)
info1 <- function(fs, ds) info_fits(fs, ds, RE, 1)
uno <- function(form_fix, d, vars, etiqueta) {
  f <- ajusta(paste("acceso ~", form_fix, "+", RE), d)
  tabla(list(f), list(d), vars, etiqueta, info1(list(f), list(d)))
}
res <- list()

# V0 · verificación: S1 (casos completos, edad de adquisición española) debe reproducir rq1_a1.csv
s1 <- con_aoa(d_en, 0)
res$V0 <- uno(FIX, s1, FOCAL, "PH7_V0_replica_S1_ES")
ref <- read.csv("results/tables/rq1_a1.csv"); ref <- ref[ref$analisis == "A1_acceso_EN_S1_completos", ]
dif_v0 <- max(abs(res$V0$est[match(FOCAL, res$V0$termino)] - ref$est[match(FOCAL, ref$termino)]))
cat(sprintf("V0: diferencia máxima con S1 de A1 = %.2g\n", dif_v0)); stopifnot(dif_v0 < 1e-3)

# K1 · Kuperman en lugar de la española, 95 ítems
dk <- con_norma(d_en, "kup_z"); stopifnot(length(unique(dk$concept_id)) == 95)
res$K1 <- uno(FIX, dk, FOCAL, "PH7_K1_kuperman_95")
# K2 · K1 sin verb, class y simple (como PH2)
res$K2 <- uno(FIX, dk[!dk$concept_id %in% meta, ], FOCAL, "PH7_K2_kuperman_sin_verb_class_simple")
# K3 · cognado + curso + edad de adquisición (Kuperman): supresión (como PH1b)
res$K3 <- uno("curso_c + aoa_z + cognado_num", dk, c("curso_c", "aoa_z", "cognado_num"), "PH7_K3_cognado_mas_kuperman")
# K4 · curso × frecuencia (como E1), con Kuperman
fK4 <- ajusta(paste("acceso ~", FIX, "+ curso_c:freq_z +", RE), dk)
k4 <- tabla(list(fK4), list(dk), FOCAL, "PH7_K4_kuperman_curso_x_frecuencia", info1(list(fK4), list(dk)))
res$K4 <- k4
# K5 · española (observada) + Kuperman juntas, 84 ítems (como PH3)
dk5 <- s1; dk5$kup_z <- it$kup_z[match(dk5$concept_id, it$concept_id)]
res$K5 <- uno(paste(FIX, "+ kup_z"), dk5, c(FOCAL, "kup_z"), "PH7_K5_ES_mas_kuperman_84")

# G1 · Glasgow en lugar de la española, imputada (m = 20)
dsG <- lapply(1:M, function(m) {
  d <- d_en; g <- glas_imp[glas_imp$imp == m, ]
  d$aoa_z <- g$glas_z[match(d$concept_id, g$concept_id)]; stopifnot(!anyNA(d$aoa_z)); d })
fsG <- lapply(dsG, function(x) ajusta(paste("acceso ~", FIX, "+", RE), x))
res$G1 <- tabla(fsG, dsG, FOCAL, "PH7_G1_glasgow_imputada_95", info1(fsG, dsG))
# G2 · Glasgow, casos completos (73 ítems)
res$G2 <- uno(FIX, con_norma(d_en, "glas_obs"), FOCAL, "PH7_G2_glasgow_completos_73")

tab <- do.call(rbind, lapply(res, function(x) x[, intersect(names(x), names(res$V0))]))
out(sig(tab), "rq1_ph7_aoa_en.csv")

# ---------- comparación de normas en los 66 ítems con las tres ----------
comunes <- it$concept_id[!is.na(it$es_edad_adquisicion) & !is.na(it$en_glasgow_edad_adquisicion)]
dc <- d_en[d_en$concept_id %in% comunes, ]
cmp <- do.call(rbind, lapply(c(ES = "aoa_obs", Glasgow = "glas_obs", Kuperman = "kup_z"), function(v) {
  d <- dc; d$aoa_z <- d[[v]]; f <- ajusta(paste("acceso ~", FIX, "+", RE), d)
  data.frame(norma = v, n_items = length(unique(d$concept_id)), aic = AIC(f), loglik = as.numeric(logLik(f)),
             or_edad_adq = exp(fixef(f)["aoa_z"]), avisos = problemas(f))
}))
cmp$norma <- c("ES", "Glasgow", "Kuperman"); cmp$delta_aic <- cmp$aic - min(cmp$aic)
sp <- function(a, b) cor(a, b, method = "spearman", use = "complete.obs")
co <- data.frame(norma = c("rho_ES_Kuperman", "rho_Glasgow_Kuperman", "rho_ES_Glasgow", "rho_Kuperman_cognado",
                           "rho_Kuperman_concrecion", "rho_Kuperman_freq_en"),
                 n_items = c(sum(!is.na(it$es_edad_adquisicion)), sum(!is.na(it$en_glasgow_edad_adquisicion)), length(comunes), 95, 95, 95),
                 aic = c(sp(it$es_edad_adquisicion, it$kup_z), sp(it$en_glasgow_edad_adquisicion, it$kup_z),
                         sp(it$es_edad_adquisicion, it$en_glasgow_edad_adquisicion), sp(it$kup_z, it$cognado_num),
                         sp(it$kup_z, it$en_brys_concrecion), sp(it$kup_z, it$zipf_en)))
names(co)[3] <- "valor"
cmp$valor <- NA; co[setdiff(names(cmp), names(co))] <- NA
cmp2 <- rbind(cmp, co[, names(cmp)])
out(sig(cmp2), "rq1_ph7_aoa_en_comparacion.csv")
writeLines(capture.output(sessionInfo()), "results/tables/rq1_ph7_sessioninfo.txt")
cat("PH7 hecho\n")
