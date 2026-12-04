# Tests de integridad de los datos procesados (ejecutar: make test)
library(testthat)
d <- read.csv(file.path("..", "data", "processed", "responses_long.csv"), stringsAsFactors = FALSE)
if (!file.exists(file.path("..", "data", "processed", "responses_long.csv"))) stop("Ejecuta antes: make data")

test_that("58 niños tras excluir la copia y el original del registro duplicado (D-011, D-019)", {
  kids <- unique(d[, c("child_id", "grade", "group")])
  expect_equal(nrow(kids), 58)
  expect_equal(as.vector(table(kids$grade)), c(18, 20, 20))
  expect_equal(as.vector(table(kids$group)), c(28, 30))
  expect_setequal(kids$child_id, sprintf("P%02d", 1:58))  # identificadores del depósito de RIUBU (D-056, D-057)
})

test_that("cada niño: 95 conceptos x 2 respuestas, cada concepto en una sola lengua", {
  per_kid <- aggregate(concept_id ~ child_id, d, length)
  expect_true(all(per_kid$concept_id == 190))
  cl <- unique(d[, c("child_id", "concept_id", "lang")])
  expect_equal(anyDuplicated(cl[, c("child_id", "concept_id")]), 0)
  expect_equal(length(unique(d$concept_id)), 95)
})

test_that("contrabalanceo: la lista en español y en inglés difieren", {
  x <- unique(d[, c("child_id", "lang", "list")])
  w <- reshape(x, idvar = "child_id", timevar = "lang", direction = "wide")
  expect_true(all(w$list.es != w$list.en))
})

test_that("recuentos de respuestas vacías y en rojo coinciden con el perfil inicial", {
  # perfil inicial con 60 registros: ES 30 + 136, EN 1199 + 1514 vacías y 64 en rojo.
  # Cada uno de los dos registros excluidos (D-011, D-019) tenía 0 vacías en ES, 63 en EN y 0 en rojo.
  expect_equal(sum(d$is_missing[d$lang == "es"]), 166)
  expect_equal(sum(d$is_missing[d$lang == "en"]), 2713 - 63 - 63)
  expect_equal(sum(d$is_red), 64)
})

test_that("no hay iniciales originales en los datos publicables", {
  expect_false("orig_id" %in% names(d))
  expect_true(all(grepl("^P[0-9]{2}$", d$child_id)))
})

test_that("tabla de ítems: 95 conceptos, 33 verbos, 33 sustantivos, 29 adjetivos", {
  it <- read.csv(file.path("..", "data", "processed", "items.csv"), stringsAsFactors = FALSE)
  expect_equal(nrow(it), 95)
  expect_equal(as.vector(table(it$pos_prevista)[c("verbo", "sustantivo", "adjetivo")]), c(33, 33, 29))
  expect_true(all(it$orto_sim >= 0 & it$orto_sim <= 1))
  expect_setequal(unique(it$concept_id), unique(d$concept_id))
  # D-020: EsPal completo en frecuencia; valoraciones subjetivas con huecos conocidos (adjetivos)
  expect_true(all(!is.na(it$espal_zipf)))
  expect_equal(sum(!is.na(it$espal_concrecion)), 72)
})

test_that("D-007: no quedan nombres propios de la lista privada en los datos publicables", {
  expect_true("is_name_masked" %in% names(d))
  expect_true(all(d$response_raw[d$is_name_masked] == "[NOMBRE]"))
  f <- file.path("..", "data", "private", "person_names.txt")
  skip_if_not(file.exists(f), "lista privada no disponible (fuera del equipo)")
  nm <- trimws(readLines(f, encoding = "UTF-8")); nm <- nm[nzchar(nm) & !startsWith(nm, "#")]
  plain <- function(x) tolower(iconv(x, "UTF-8", "ASCII//TRANSLIT"))
  toks <- unlist(regmatches(plain(d$response_raw), gregexpr("[a-z]+", plain(d$response_raw))))
  keep <- plain(d$response_raw) %in% c("harry potter", "mario kart")
  toks_flag <- vapply(regmatches(plain(d$response_raw), gregexpr("[a-z]+", plain(d$response_raw))),
                      function(t) any(t %in% nm), logical(1))
  expect_equal(sum(toks_flag & !keep), 0)
})

test_that("pares únicos y muestra piloto coherentes", {
  p <- read.csv(file.path("..", "data", "processed", "pairs.csv"), stringsAsFactors = FALSE)
  expect_equal(sum(p$n_tokens), sum(!d$is_missing))
  expect_equal(anyDuplicated(p$pair_id), 0)
  s <- read.csv(file.path("..", "coding", "pilot", "muestra_piloto_clave.csv"), stringsAsFactors = FALSE)
  expect_equal(nrow(s), 200); expect_equal(as.vector(table(s$lang)), c(100, 100))
  expect_true(all(s$pair_id %in% p$pair_id))
  expect_false(any(s$auto_nombre))
  for (cod in c("A", "B", "LLM")) {  # las plantillas ciegas corresponden a la muestra vigente
    pl <- read.csv(file.path("..", "coding", "pilot", paste0("plantilla_", cod, ".csv")), stringsAsFactors = FALSE)
    expect_identical(pl$pair_id, s$pair_id)
  }
})
