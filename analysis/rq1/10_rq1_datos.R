# RQ1 · Preparación de datos e imputación (SAP: docs/analysis-plans/rq1.md, D-032)
# Uso: Rscript analysis/rq1/10_rq1_datos.R   (desde la raíz del repositorio)
# Salidas: data/processed/rq1/rq1_obs.csv, rq1_items.csv, rq1_aoa_imp.csv
suppressPackageStartupMessages({library(mice)})
set.seed(20261106)
dir.create("data/processed/rq1", showWarnings = FALSE, recursive = TRUE)

r <- read.csv("data/processed/responses_long.csv", stringsAsFactors = FALSE)
it <- read.csv("data/processed/items.csv", stringsAsFactors = FALSE)
stopifnot(length(unique(r$child_id)) == 58, nrow(it) == 95)

# Definición de respuesta (D-052). RQ1_CODIFICACION = "final" (por defecto desde el 2026-12-02):
# celda no vacía cuyo estado léxico en la codificación final (D-048) no es no-palabra, derivación
# inventada ni palabra de la otra lengua (D-013, D-018); [NOMBRE], repeticiones y faltas de
# ortografía cuentan como respuesta. "auto" = versión del 2026-11-06 (celda no vacía y no roja).
lg <- function(x) toupper(as.character(x)) == "TRUE"
codif <- Sys.getenv("RQ1_CODIFICACION", "final")
if (codif == "final") {
  q <- read.csv("data/processed/rq2/rq2_obs.csv", stringsAsFactors = FALSE)
  q <- q[, c("child_id", "lang", "concept_id", "resp_order", "estado_lexico")]
  r <- merge(r, q, by = c("child_id", "lang", "concept_id", "resp_order"), all.x = TRUE)
  stopifnot(all(is.na(r$estado_lexico) == lg(r$is_missing)))   # cada respuesta no vacía tiene código
  r$resp <- !lg(r$is_missing) & !(r$estado_lexico %in% c("no_palabra", "derivacion_inventada", "otra_lengua"))
  cat(sprintf("Respuestas no vacías que dejan de contar: %d (%s)\n", sum(!lg(r$is_missing) & !r$resp),
              paste(names(table(r$estado_lexico[!lg(r$is_missing) & !r$resp])), table(r$estado_lexico[!lg(r$is_missing) & !r$resp]), collapse = ", ")))
} else {
  r$resp <- !lg(r$is_missing) & !lg(r$is_red)
}

key <- c("child_id", "grade", "sex", "group", "lang", "list", "concept_id")
r1 <- r[r$resp_order == 1, c(key, "resp")]; names(r1)[names(r1) == "resp"] <- "r1"
r2 <- r[r$resp_order == 2, c(key, "resp")]; names(r2)[names(r2) == "resp"] <- "r2"
o <- merge(r1, r2, by = key, all = TRUE)
stopifnot(!anyNA(o$r1), !anyNA(o$r2))
o$acceso <- as.integer(o$r1 | o$r2)
o$prof <- ifelse(o$acceso == 1, as.integer(o$r1 & o$r2), NA)

# Predictores del ítem
it$cognado_num <- c(no = 0, parcial = 0.5, cognado = 1)[it$cognado]
stopifnot(!anyNA(it$cognado_num))
tasa <- aggregate(acceso ~ concept_id + lang, data = o, FUN = mean)
it$tasa_en <- tasa$acceso[tasa$lang == "en"][match(it$concept_id, tasa$concept_id[tasa$lang == "en"])]
it$tasa_es <- tasa$acceso[tasa$lang == "es"][match(it$concept_id, tasa$concept_id[tasa$lang == "es"])]

# z en la escala de los 95 ítems (edad de adquisición: media y DE de los 84 observados)
z <- function(x) (x - mean(x, na.rm = TRUE)) / sd(x, na.rm = TRUE)
it$conc_z <- z(it$en_brys_concrecion)
it$freq_en_z <- z(it$zipf_en)
it$freq_es_z <- z(it$zipf_es)
it$fam_z <- z(it$gpt_familiaridad)
it$orto_z <- z(it$orto_sim)
aoa_m <- mean(it$es_edad_adquisicion, na.rm = TRUE); aoa_s <- sd(it$es_edad_adquisicion, na.rm = TRUE)
it$aoa_z <- (it$es_edad_adquisicion - aoa_m) / aoa_s

# Imputación múltiple a nivel de ítem (PMM, m = 20), con la VD en el modelo de imputación
imp_df <- data.frame(
  aoa = it$es_edad_adquisicion, aoa_glasgow = it$en_glasgow_edad_adquisicion,
  conc = it$en_brys_concrecion, fam_gpt = it$gpt_familiaridad,
  zipf_es = it$zipf_es, zipf_en = it$zipf_en, cognado = it$cognado_num,
  pos = factor(it$pos_prevista), tasa_en = it$tasa_en, tasa_es = it$tasa_es)
meth <- make.method(imp_df); meth[] <- ""; meth[c("aoa", "aoa_glasgow")] <- "pmm"
imp <- mice(imp_df, m = 20, maxit = 20, method = meth, seed = 20261106, printFlag = FALSE)
aoa_imp <- do.call(rbind, lapply(1:20, function(m) {
  d <- complete(imp, m)
  data.frame(concept_id = it$concept_id, imp = m, aoa = d$aoa, aoa_z = (d$aoa - aoa_m) / aoa_s)
}))

o$curso_c <- o$grade - 5
o <- o[order(o$lang, o$child_id, o$concept_id), ]
cols_it <- c("concept_id", "cue_es", "cue_en", "pos_prevista", "equivalencia", "cognado", "cognado_num",
             "es_edad_adquisicion", "en_glasgow_edad_adquisicion", "en_brys_concrecion", "zipf_en", "zipf_es",
             "gpt_familiaridad", "orto_sim", "aoa_z", "conc_z", "freq_en_z", "freq_es_z", "fam_z", "orto_z",
             "tasa_en", "tasa_es")
write.csv(o, "data/processed/rq1/rq1_obs.csv", row.names = FALSE)
write.csv(it[, cols_it], "data/processed/rq1/rq1_items.csv", row.names = FALSE)
write.csv(aoa_imp, "data/processed/rq1/rq1_aoa_imp.csv", row.names = FALSE)

# Comprobaciones literales del SAP (T1)
ta <- tapply(o$acceso, o$lang, mean); tp <- tapply(o$prof, o$lang, mean, na.rm = TRUE)
cat(sprintf("n obs: en %d, es %d\n", sum(o$lang == "en"), sum(o$lang == "es")))
cat(sprintf("Acceso: en %.3f, es %.3f | Profundidad: en %.3f, es %.3f\n", ta["en"], ta["es"], tp["en"], tp["es"]))
if (codif == "auto") stopifnot(round(ta["en"], 3) == 0.616, round(ta["es"], 3) == 0.984,
                               round(tp["en"], 3) == 0.692, round(tp["es"], 3) == 0.966)
cat(sprintf("Edad de adquisición imputada en %d ítems; media de los imputados %.2f (observados %.2f)\n",
            sum(is.na(it$es_edad_adquisicion)),
            mean(aoa_imp$aoa[aoa_imp$concept_id %in% it$concept_id[is.na(it$es_edad_adquisicion)]]), aoa_m))
