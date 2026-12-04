# RQ1 · PH7 ampliada: edad de adquisición L2 de hispanohablantes (Rodríguez-Cuadrado et al., 2022) (D-046)
# Post hoc, NO confirmatorio. No modifica PH7 (10d_rq1_aoa_en.R).
# Uso: Rscript analysis/rq1/10e_rq1_aoa_l2.R   (desde la raíz del repositorio)
# Requiere: 10_rq1_datos.R; data/external/rodriguezcuadrado2022/rc2022_aoa_l2_estimulos.tsv (extraer_estimulos.py);
#           data/external/normas_en/kuperman2012_aoa_estimulos_en.tsv
# Salidas: results/tables/rq1_ph7b_aoa_l2.csv, rq1_ph7b_aoa_l2_comparacion.csv, rq1_ph7b_sessioninfo.txt
#
# Reutiliza las funciones y los datos de 10_rq1_modelos.R sin ejecutar ninguno de sus bloques.
commandArgs <- function(trailingOnly = FALSE) "solo_funciones"
source("analysis/rq1/10_rq1_modelos.R")
rm(commandArgs)
suppressPackageStartupMessages(library(mice))

# ---------- normas ----------
rc <- read.delim("data/external/rodriguezcuadrado2022/rc2022_aoa_l2_estimulos.tsv", stringsAsFactors = FALSE, na.strings = "NA")
k <- read.delim("data/external/normas_en/kuperman2012_aoa_estimulos_en.tsv", stringsAsFactors = FALSE)
stopifnot(nrow(rc) == 95, sum(!is.na(rc$rc_aoa_l2)) == 47, nrow(k) == 95)
z <- function(x) (x - mean(x, na.rm = TRUE)) / sd(x, na.rm = TRUE)
it$rc_aoa <- rc$rc_aoa_l2[match(it$concept_id, rc$concept_id)]
it$kup_aoa <- k$kup_aoa[match(it$concept_id, k$concept_id)]
it$rc_z <- z(it$rc_aoa); it$kup_z <- z(it$kup_aoa); it$glas_z <- z(it$en_glasgow_edad_adquisicion)
rc_m <- mean(it$rc_aoa, na.rm = TRUE); rc_s <- sd(it$rc_aoa, na.rm = TRUE)
for (v in c("rc_z", "kup_z", "glas_z")) d_en[[v]] <- it[[v]][match(d_en$concept_id, it$concept_id)]
d_en$es_z <- d_en$aoa_obs                      # española observada (NA en 11 ítems)
con_norma <- function(d, norma) { d$aoa_z <- d[[norma]]; d[!is.na(d$aoa_z), ] }

RE <- RE_EN[1]
# Ajuste con la estructura de A1; si hay avisos, regla de reserva de A1 (elige)
uno <- function(form_fix, d, vars, etiqueta, reserva = TRUE) {
  el <- if (reserva) elige("acceso", form_fix, RE_EN, d) else
    list(re = RE, nivel = 1, fit = ajusta(paste("acceso ~", form_fix, "+", RE), d))
  tabla(list(el$fit), list(d), vars, etiqueta, info_fits(list(el$fit), list(d), el$re, el$nivel))
}
res <- list()

# L1 · norma L2 en lugar de la española, casos completos (47 ítems)
d1 <- con_norma(d_en, "rc_z"); stopifnot(length(unique(d1$concept_id)) == 47)
res$L1 <- uno(FIX, d1, FOCAL, "PH7b_L1_aoa_L2_completos_47")
# L4 · L1 sin simple (verb y class no están en la base)
simple <- it$concept_id[it$cue_en == "Simple"]
res$L4 <- uno(FIX, d1[d1$concept_id != simple, ], FOCAL, "PH7b_L4_aoa_L2_sin_simple_46")
# L3 · L2 + Kuperman (47) y L2 + española (45)
d3 <- d1; res$L3a <- uno(paste(FIX, "+ kup_z"), d3, c(FOCAL, "kup_z"), "PH7b_L3a_aoa_L2_mas_kuperman_47")
d3b <- d1[!is.na(d1$es_z), ]
res$L3b <- uno(paste(FIX, "+ es_z"), d3b, c(FOCAL, "es_z"), "PH7b_L3b_aoa_L2_mas_ES_45")

# L2 · las cuatro normas en los 45 ítems comunes, misma estructura aleatoria (comparables por AIC)
comunes <- it$concept_id[!is.na(it$rc_aoa) & !is.na(it$es_edad_adquisicion) & !is.na(it$glas_z)]
stopifnot(length(comunes) == 45)
dc <- d_en[d_en$concept_id %in% comunes, ]
normas <- c(ES = "es_z", Glasgow = "glas_z", Kuperman = "kup_z", L2_RC2022 = "rc_z")
cmp <- list()
for (nm in names(normas)) {
  d <- dc; d$aoa_z <- d[[normas[nm]]]
  f <- ajusta(paste("acceso ~", FIX, "+", RE), d)
  res[[paste0("L2_", nm)]] <- tabla(list(f), list(d), FOCAL, paste0("PH7b_L2_comunes45_", nm), info_fits(list(f), list(d), RE, 1))
  cmp[[nm]] <- data.frame(norma = nm, n_items = 45, aic = AIC(f), loglik = as.numeric(logLik(f)),
                          or_edad_adq = exp(fixef(f)["aoa_z"]), avisos = problemas(f), valor = NA)
}
cmp <- do.call(rbind, cmp); cmp$delta_aic <- cmp$aic - min(cmp$aic)

# L5 · norma L2 imputada en los 95 ítems (sensibilidad secundaria: falta el 51 %)
imp_df <- data.frame(
  aoa = it$es_edad_adquisicion, aoa_glasgow = it$en_glasgow_edad_adquisicion, aoa_l2 = it$rc_aoa, aoa_kup = it$kup_aoa,
  conc = it$en_brys_concrecion, fam_gpt = it$gpt_familiaridad,
  zipf_es = it$zipf_es, zipf_en = it$zipf_en, cognado = it$cognado_num,
  pos = factor(it$pos_prevista), tasa_en = it$tasa_en, tasa_es = it$tasa_es)
meth <- make.method(imp_df); meth[] <- ""; meth[c("aoa", "aoa_glasgow", "aoa_l2")] <- "pmm"
mi <- mice(imp_df, m = M, maxit = 20, method = meth, seed = 20261118, printFlag = FALSE)
dsL <- lapply(1:M, function(m) {
  x <- complete(mi, m); d <- d_en
  d$aoa_z <- ((x$aoa_l2 - rc_m) / rc_s)[match(d$concept_id, it$concept_id)]; stopifnot(!anyNA(d$aoa_z)); d })
fsL <- lapply(dsL, function(x) ajusta(paste("acceso ~", FIX, "+", RE), x))
res$L5 <- tabla(fsL, dsL, FOCAL, "PH7b_L5_aoa_L2_imputada_95", info_fits(fsL, dsL, RE, 1))

tab <- do.call(rbind, lapply(res, function(x) x[, intersect(names(x), names(res$L1))]))
out(sig(tab), "rq1_ph7b_aoa_l2.csv")

# ---------- correlaciones de la norma L2 ----------
sp <- function(a, b) cor(a, b, method = "spearman", use = "complete.obs")
nn <- function(a, b) sum(!is.na(a) & !is.na(b))
pares <- list(Kuperman = it$kup_aoa, Glasgow = it$en_glasgow_edad_adquisicion, ES = it$es_edad_adquisicion,
              cognado = it$cognado_num, freq_en = it$zipf_en, concrecion = it$en_brys_concrecion, tasa_acceso_en = it$tasa_en)
co <- do.call(rbind, lapply(names(pares), function(p)
  data.frame(norma = paste0("rho_L2_", p), n_items = nn(it$rc_aoa, pares[[p]]), aic = NA, loglik = NA,
             or_edad_adq = NA, avisos = NA, valor = sp(it$rc_aoa, pares[[p]]), delta_aic = NA)))
# ¿Los 47 ítems cubiertos difieren de los otros 48? (selección de la base)
cob <- !is.na(it$rc_aoa)
extra <- data.frame(norma = c("media_kuperman_cubiertos", "media_kuperman_no_cubiertos", "tasa_acceso_en_cubiertos", "tasa_acceso_en_no_cubiertos"),
                    n_items = c(sum(cob), sum(!cob), sum(cob), sum(!cob)), aic = NA, loglik = NA, or_edad_adq = NA, avisos = NA,
                    valor = c(mean(it$kup_aoa[cob]), mean(it$kup_aoa[!cob]), mean(it$tasa_en[cob]), mean(it$tasa_en[!cob])), delta_aic = NA)
out(sig(rbind(cmp, co, extra)), "rq1_ph7b_aoa_l2_comparacion.csv")
writeLines(capture.output(sessionInfo()), "results/tables/rq1_ph7b_sessioninfo.txt")
cat("PH7b hecho\n")
