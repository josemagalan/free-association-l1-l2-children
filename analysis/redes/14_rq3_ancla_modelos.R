# RQ3 · Enmienda 1: ancla adulta (D-041; plan: docs/analysis-plans/rq3.md). Exploratorio planificado.
# Uso: Rscript analysis/redes/14_rq3_ancla_modelos.R [a1] [curso] [a2] [a2comp] [a3] [sens] [diag] [s11]
# Orden obligatorio (D-043): a1 curso a2 a2comp a3 sens diag; s11 (D-044) es independiente.
# Requiere: analysis/redes/14_ancla_redes.py medidas -> data/private/ancla/rq3_ancla_respuestas.csv (privado)
# Salidas (solo estadísticos): results/tables/rq3b_*.csv
# Cambios respecto a la v1 tras la revisión tier 2: LRT con el mejor de varios optimizadores (y comprobación
# de que el modelo reducido no tiene mayor verosimilitud); misma estructura aleatoria en principal y
# sensibilidades; IC de Wald como principal; sin bootstrap solo por niños; A2 con efecto aleatorio de respuesta.
suppressPackageStartupMessages(library(lme4))
args <- commandArgs(TRUE)
que <- if (length(args)) args else c("a1", "curso", "a2", "a2comp", "a3", "sens", "diag")
SEED <- 20261117
dir.create("results/tables", recursive = TRUE, showWarnings = FALSE)
out <- function(x, f) write.csv(x, file.path("results/tables", f), row.names = FALSE)
sig <- function(d) { for (k in names(d)) if (is.numeric(d[[k]])) d[[k]] <- signif(d[[k]], 6); d }
OPT <- c("bobyqa", "Nelder_Mead", "nloptwrap")

leer <- function(f) {
  d <- read.csv(f, stringsAsFactors = FALSE, na.strings = c("", "NA"))
  for (k in c("coincide_estimulo", "vecino", "conjunto_vecino", "palabra_es")) d[[k]][is.na(d[[k]])] <- ""
  d$lk <- ifelse(d$grupo == "ninos", d$lengua, 0)          # pendiente de lengua solo identificable en niños
  d
}
d <- leer("data/private/ancla/rq3_ancla_respuestas.csv")
A <- d[d$equivalencia != "no_equivalente" & !is.na(d$ventaja_logit), ]
stopifnot(all(c("ninos", "adultos") %in% A$grupo), length(unique(A$child_id[A$grupo == "ninos"])) == 58)

problemas <- function(f) {
  vc <- as.data.frame(VarCorr(f)); cors <- vc$sdcor[!is.na(vc$var2)]
  msg <- c(f@optinfo$conv$lme4$messages, if (isSingular(f)) "singular",
           if (length(cors) && (any(is.na(cors)) || any(abs(cors) > 0.99, na.rm = TRUE))) "correlación en el límite")
  if (length(msg)) paste(unique(msg), collapse = "; ") else ""
}
# Ajuste ML con el mejor de varios optimizadores (evita los óptimos locales de la v1)
mejor <- function(form, dat, glmm = FALSE) {
  fits <- lapply(if (glmm) c("bobyqa", "nloptwrap") else OPT, function(o) tryCatch(
    if (glmm) glmer(form, dat, family = binomial, control = glmerControl(optimizer = o, optCtrl = list(maxfun = 2e5)))
    else lmer(form, dat, REML = FALSE, control = lmerControl(optimizer = o, optCtrl = list(maxfun = 2e5))),
    error = function(e) NULL))
  fits <- Filter(Negate(is.null), fits)
  fits[[which.max(sapply(fits, logLik))]]
}
lrt <- function(full, red) {
  l1 <- as.numeric(logLik(full)); l0 <- as.numeric(logLik(red))
  df <- attr(logLik(full), "df") - attr(logLik(red), "df")
  chi <- max(2 * (l1 - l0), 0)
  c(chisq = chi, df = df, p = pchisq(chi, df, lower.tail = FALSE), reducido_mejor = as.numeric(l0 > l1 + 1e-6))
}
wald <- function(f, t) { co <- summary(f)$coefficients
  data.frame(termino = t, estimacion = co[t, 1], ee = co[t, 2], ic_inf = co[t, 1] - 1.96 * co[t, 2],
             ic_sup = co[t, 1] + 1.96 * co[t, 2]) }

# ---------- A1-ancla ----------
# (1 + lk | participante) dio ajuste singular (varianza de la pendiente de lengua de los niños = 0;
# correlación 1): se simplifica igual en el principal y en todas las sensibilidades.
RE1 <- "(1 | participante) + (1 + lengua + grupo_c + lengua:grupo_c || concept_id)"
F1 <- function(y = "ventaja_logit", re = RE1) as.formula(paste(y, "~ lengua * grupo_c +", re))
a1 <- function(dat, y = "ventaja_logit", etiqueta = "A1-ancla", re = RE1) {
  full <- mejor(F1(y, re), dat)
  red <- mejor(update(F1(y, re), . ~ . - lengua:grupo_c), dat)
  l <- lrt(full, red)
  b <- fixef(full); V <- as.matrix(vcov(full))
  comb <- function(w) c(sum(w * b), sqrt(drop(t(w) %*% V %*% w)))
  wn <- setNames(rep(0, length(b)), names(b)); wn["lengua"] <- 1; wn["lengua:grupo_c"] <- 0.5
  wa <- wn; wa["lengua:grupo_c"] <- -0.5
  bn <- comb(wn); ba <- comb(wa)
  r <- rbind(wald(full, "lengua:grupo_c"),
             data.frame(termino = c("B1 ninos", "B1 adultos"), estimacion = c(bn[1], ba[1]), ee = c(bn[2], ba[2]),
                        ic_inf = c(bn[1], ba[1]) - 1.96 * c(bn[2], ba[2]), ic_sup = c(bn[1], ba[1]) + 1.96 * c(bn[2], ba[2])))
  r$chisq <- c(l["chisq"], NA, NA); r$p <- c(l["p"], NA, NA); r$reducido_mejor <- c(l["reducido_mejor"], NA, NA)
  r$analisis <- etiqueta; r$n <- nrow(dat); r$n_ninos <- sum(dat$grupo == "ninos")
  r$n_adultos <- sum(dat$grupo == "adultos"); r$conceptos <- length(unique(dat$concept_id))
  r$efectos_aleatorios <- re; r$nota <- problemas(full)
  list(tabla = r, fit = full)
}
if ("a1" %in% que) {
  r <- a1(A)
  saveRDS(r$fit, "data/private/ancla/fit_a1b.rds")
  pr <- tryCatch(confint(r$fit, parm = "lengua:grupo_c", method = "profile", quiet = TRUE), error = function(e) NULL)
  t1 <- r$tabla
  t1$ic_perfil_inf <- c(if (is.null(pr)) NA else pr[1, 1], NA, NA)
  t1$ic_perfil_sup <- c(if (is.null(pr)) NA else pr[1, 2], NA, NA)
  out(sig(t1), "rq3b_a1.csv")
  out(sig(as.data.frame(VarCorr(r$fit))), "rq3b_a1_varcorr.csv")
  desc <- aggregate(cbind(pct_propia, pct_otra, ventaja_logit, arista, arista_otra, cero) ~ grupo + lang, A, mean)
  desc$n <- aggregate(ventaja_logit ~ grupo + lang, A, length)$ventaja_logit
  out(sig(desc), "rq3b_a1_celdas.csv")
  # medias de las 4 celdas por red (para mostrar de dónde sale cada B1)
  print(t1[, c("termino", "estimacion", "ic_inf", "ic_sup", "chisq", "p", "reducido_mejor", "nota")]); print(desc)
}

# ---------- Curso (solo niños) ----------
if ("curso" %in% que) {
  K <- A[A$grupo == "ninos", ]
  REk <- "(1 | child_id) + (1 + lengua || concept_id)"   # pendiente de lengua por niño: varianza 0
  full <- mejor(as.formula(paste("ventaja_logit ~ lengua * curso_c +", REk)), K)
  red <- mejor(as.formula(paste("ventaja_logit ~ lengua + curso_c +", REk)), K)
  l <- lrt(full, red)
  tc <- wald(full, c("lengua", "lengua:curso_c"))
  tc$chisq <- c(NA, l["chisq"]); tc$p <- c(NA, l["p"]); tc$n <- nrow(K); tc$efectos_aleatorios <- REk
  tc$nota <- problemas(full)
  out(sig(tc), "rq3b_curso.csv"); print(tc)
}

# ---------- A2-ancla ----------
largo <- function(dat) {
  dat$token <- seq_len(nrow(dat))
  base <- dat[, c("token", "participante", "lk", "concept_id", "lengua", "grupo_c")]
  rbind(data.frame(base, red = -0.5, arista = dat$arista), data.frame(base, red = 0.5, arista = dat$arista_otra))
}
# D-042: con la pendiente por concepto del término contrastado (revisión tier 2, 2.ª ronda)
RE2 <- "(1 | token) + (1 | participante) + (1 + red + lengua + red:lengua + red:lengua:grupo_c || concept_id)"
a2 <- function(dat, etiqueta = "A2-ancla") {
  L <- largo(dat)
  f <- as.formula(paste("arista ~ red * lengua * grupo_c +", RE2))
  full <- mejor(f, L, glmm = TRUE)
  red <- mejor(update(f, . ~ . - red:lengua:grupo_c), L, glmm = TRUE)
  l <- lrt(full, red)
  r <- wald(full, c("red:lengua:grupo_c", "red:lengua"))
  r$chisq <- c(l["chisq"], NA); r$p <- c(l["p"], NA); r$reducido_mejor <- c(l["reducido_mejor"], NA)
  r$analisis <- etiqueta; r$n <- nrow(dat); r$efectos_aleatorios <- RE2; r$nota <- problemas(full)
  r
}
if ("a2" %in% que) {
  t2 <- a2(A)
  # Holm sobre los dos contrastes principales (A1 y A2)
  t1 <- read.csv("results/tables/rq3b_a1.csv")
  ph <- p.adjust(c(t1$p[t1$termino == "lengua:grupo_c"], t2$p[1]), "holm")
  t2$p_holm <- c(ph[2], NA)
  t1$p_holm <- ifelse(t1$termino == "lengua:grupo_c", ph[1], NA); out(t1, "rq3b_a1.csv")
  out(sig(t2), "rq3b_a2.csv"); print(t2)
}

# A2 descompuesto (D-042, a petición de la revisión de validez): red propia y otra red por separado.
# En la otra red ningún grupo pertenece a la población que la construyó.
if ("a2comp" %in% que) {
  comp <- function(y, et) {
    f <- as.formula(paste(y, "~ lengua * grupo_c + (1 | participante) + (1 + lengua + grupo_c || concept_id)"))
    full <- mejor(f, A, glmm = TRUE); red <- mejor(update(f, . ~ . - lengua:grupo_c), A, glmm = TRUE)
    l <- lrt(full, red); r <- wald(full, "lengua:grupo_c"); r$chisq <- l["chisq"]; r$p <- l["p"]
    r$analisis <- et; r$nota <- problemas(full); r
  }
  tc <- rbind(comp("arista", "A2 red propia"), comp("arista_otra", "A2 otra red (ningún grupo pertenece)"))
  out(sig(tc), "rq3b_a2_componentes.csv"); print(tc)
}

# ---------- A3-ancla ----------
# la varianza de lengua:grupo_c entre conceptos se estima en 0 (ajuste singular): se quita ese componente
RE3 <- "(1 | participante) + (1 + lengua + grupo_c || concept_id)"
a3 <- function(dat, etiqueta) {
  f <- as.formula(paste("logit_vecino ~ lengua * grupo_c +", RE3))
  full <- mejor(f, dat); red <- mejor(update(f, . ~ . - lengua:grupo_c), dat)
  l <- lrt(full, red)
  r <- wald(full, c("lengua:grupo_c", "lengua"))
  r$chisq <- c(l["chisq"], NA); r$p <- c(l["p"], NA); r$reducido_mejor <- c(l["reducido_mejor"], NA)
  r$analisis <- etiqueta; r$n <- nrow(dat); r$conceptos <- length(unique(dat$concept_id))
  r$efectos_aleatorios <- RE3; r$nota <- problemas(full)
  r
}
# A3 por concepto (principal tras la 2.ª ronda, D-042): diferencia en diferencias de las medias de
# logit_vecino en cada concepto con las cuatro celdas, y prueba t (y Wilcoxon) entre conceptos
por_concepto <- function(dat, etiqueta) {
  m <- aggregate(logit_vecino ~ concept_id + grupo + lang, dat, mean)
  m$cel <- paste(m$grupo, m$lang, sep = "_")
  w <- reshape(m[, c("concept_id", "cel", "logit_vecino")], idvar = "concept_id", timevar = "cel", direction = "wide")
  names(w) <- sub("logit_vecino.", "", names(w))
  w <- w[complete.cases(w), ]
  did <- (w$ninos_en - w$ninos_es) - (w$adultos_en - w$adultos_es)
  tt <- t.test(did); wx <- suppressWarnings(wilcox.test(did, exact = FALSE))
  data.frame(analisis = etiqueta, termino = "DiD por concepto", estimacion = mean(did), ee = sd(did) / sqrt(length(did)),
             ic_inf = tt$conf.int[1], ic_sup = tt$conf.int[2], chisq = NA, p = tt$p.value, reducido_mejor = NA,
             n = nrow(dat), conceptos = length(did), efectos_aleatorios = "media por concepto; t con gl = conceptos − 1",
             nota = sprintf("Wilcoxon p = %.3f; positivos %d de %d", wx$p.value, sum(did > 0), length(did)))
}
if ("a3" %in% que) {
  V <- d[d$conjunto_vecino == "principal" & !is.na(d$logit_vecino), ]
  V15 <- d[d$conjunto_vecino != "" & !is.na(d$logit_vecino), ]
  Vq <- V[V$equivalencia != "no_equivalente", ]
  t3 <- rbind(por_concepto(V, "A3-ancla por concepto (principal)"),
              por_concepto(Vq, "A3-ancla por concepto, sin parejas no equivalentes"),
              por_concepto(V[V$arista == 0, ], "A3-ancla por concepto, solo respuestas que no son asociaciones adultas directas"),
              por_concepto(V15, "A3-ancla por concepto, 15 vecinos"),
              a3(V, "A3-ancla modelo mixto (10 vecinos; costa sin adultos ES)"),
              a3(V[V$concept_id %in% unique(V$concept_id[V$grupo == "adultos" & V$lang == "es"]), ], "A3-ancla modelo mixto (9 conceptos con las 4 celdas)"))
  out(sig(t3), "rq3b_a3.csv")
  desc <- aggregate(pct_vecino ~ concept_id + vecino + grupo + lang, V, mean)
  desc$n <- aggregate(pct_vecino ~ concept_id + vecino + grupo + lang, V, length)$pct_vecino
  out(sig(desc), "rq3b_a3_descriptivos.csv")
  print(t3[, c("analisis", "termino", "estimacion", "ic_inf", "ic_sup", "p", "conceptos", "nota")])
}

# ---------- Sensibilidades ----------
PEN <- c("listo", "coche", "gafas", "piso", "bolígrafo", "boli", "enfadado", "enfado", "enfadar", "enfadarse",
         "deberes", "ordenador", "móvil", "zumo", "patata", "conducir", "coger", "guay", "mono", "chaval", "tío",
         "vale", "aparcar", "melocotón", "nevera", "cazadora", "autobús", "billete", "piscina", "camiseta",
         "calcetín", "grifo", "tirita", "césped", "cole", "mates", "chulo", "gilipollas", "jersey", "tarta",
         "bocadillo", "falda")
if ("sens" %in% que) {
  # S10: lista de la revisión de validez; se aplica a la palabra española de los niños (sus respuestas
  # españolas y las traducciones de las inglesas) y a las traducciones de los adultos anglohablantes
  pen <- tolower(A$palabra_es) %in% PEN & !(A$grupo == "adultos" & A$lang == "es")
  s <- rbind(a1(A)$tabla,
             a1(A[A$coincide_estimulo == "", ], etiqueta = "S1 sin coincidencias con estímulos")$tabla,
             a1(A[A$revisar == 0, ], etiqueta = "S2 sin traducciones dudosas (los dos grupos)")$tabla,
             a1(A[A$equivalencia == "buena", ], etiqueta = "S4 solo equivalencia buena")$tabla,
             a1(A[A$resp_order == 1, ], etiqueta = "S5 solo primera respuesta")$tabla,
             a1(A, y = "I(pct_otra - pct_propia)", etiqueta = "S6 percentil sin logit")$tabla,
             a1(A[A$es_estimulo == 0, ], etiqueta = "S7 sin respuestas que son estímulos")$tabla,
             a1(A[A$cero == 0, ], etiqueta = "S9 sin pares con coseno 0")$tabla,
             a1(A[!pen, ], etiqueta = "S10 sin palabras peninsulares")$tabla)
  out(sig(s), "rq3b_sens.csv")
  # S9, primera parte: proporción de cosenos 0 por grupo × lengua × red (modelo logístico)
  z <- rbind(data.frame(A[, c("participante", "concept_id", "grupo_c", "lengua")], red = -0.5, cero = as.numeric(A$cerc == 0)),
             data.frame(A[, c("participante", "concept_id", "grupo_c", "lengua")], red = 0.5, cero = as.numeric(A$cerc_otra == 0)))
  fz <- mejor(cero ~ red * lengua * grupo_c + (1 | participante) + (1 | concept_id), z, glmm = TRUE)
  fz0 <- mejor(cero ~ red * lengua * grupo_c - red:lengua:grupo_c + (1 | participante) + (1 | concept_id), z, glmm = TRUE)
  lz <- lrt(fz, fz0); tz <- wald(fz, c("red:lengua:grupo_c", "red:lengua", "red"))
  tz$chisq <- c(lz["chisq"], NA, NA); tz$p <- c(lz["p"], NA, NA)
  out(sig(tz), "rq3b_sens_ceros.csv")
  s2 <- rbind(a2(A[A$coincide_estimulo == "", ], "S1"), a2(A[A$revisar == 0, ], "S2"),
              a2(A[A$equivalencia == "buena", ], "S4"), a2(A[A$es_estimulo == 0, ], "S7"), a2(A[!pen, ], "S10"))
  out(sig(s2), "rq3b_sens_a2.csv")
  print(s[s$termino == "lengua:grupo_c", c("analisis", "estimacion", "ic_inf", "ic_sup", "p", "reducido_mejor", "nota")])
  print(s2[s2$termino == "red:lengua:grupo_c", c("analisis", "estimacion", "ic_inf", "ic_sup", "p", "nota")]); print(tz)
}

if ("diag" %in% que) {
  f <- readRDS("data/private/ancla/fit_a1b.rds"); r <- residuals(f)
  dg <- data.frame(medida = c("asimetria_residuos", "curtosis_residuos", "cor_ajustados_residuos"),
                   valor = c(mean(((r - mean(r)) / sd(r))^3), mean(((r - mean(r)) / sd(r))^4), cor(fitted(f), r)))
  out(sig(dg), "rq3b_diag.csv"); print(dg)
  writeLines(capture.output(sessionInfo()), "results/tables/rq3b_sessioninfo.txt")
}

# ---------- S11 (D-044): segunda partición del ancla (otra semilla) ----------
# Mismos modelos y estructuras aleatorias que el análisis principal; sin contraste propio.
if ("s11" %in% que) {
  d11 <- leer("data/private/ancla_s11/rq3_ancla_respuestas.csv")
  A11 <- d11[d11$equivalencia != "no_equivalente" & !is.na(d11$ventaja_logit), ]
  stopifnot(length(unique(A11$child_id[A11$grupo == "ninos"])) == 58)
  r1 <- a1(A11, etiqueta = "S11 A1-ancla")$tabla
  r2 <- a2(A11, "S11 A2-ancla")
  V11 <- d11[d11$conjunto_vecino == "principal" & !is.na(d11$logit_vecino), ]
  r3 <- rbind(por_concepto(V11, "S11 A3-ancla por concepto (principal)"),
              por_concepto(V11[V11$arista == 0, ], "S11 A3-ancla por concepto, solo respuestas que no son asociaciones adultas directas"))
  cols <- c("analisis", "termino", "estimacion", "ee", "ic_inf", "ic_sup", "chisq", "p", "n", "nota")
  for (k in cols) for (nm in c("r1", "r2", "r3")) { x <- get(nm); if (!k %in% names(x)) { x[[k]] <- NA; assign(nm, x) } }
  t11 <- rbind(r1[, cols], r2[, cols], r3[, cols])
  cel <- aggregate(cbind(pct_propia, pct_otra, ventaja_logit, arista, arista_otra, cero) ~ grupo + lang, A11, mean)
  cel$n <- aggregate(ventaja_logit ~ grupo + lang, A11, length)$ventaja_logit
  out(sig(t11), "rq3b_s11.csv"); out(sig(cel), "rq3b_s11_celdas.csv")
  print(t11[, c("analisis", "termino", "estimacion", "ic_inf", "ic_sup", "p", "nota")]); print(cel)
}
