# Called by ensemble.py. Work in a temporary directory, using only the GAM features.
suppressPackageStartupMessages(library(mgcv))
if (as.character(packageVersion("mgcv")) != "1.9.1") {
  warning("The reference GAM used mgcv 1.9-1")
}
xx <- sprintf("x%02d", 1:66)
extras <- c("NPP", "CWC", "Ksat_log10", "SBIO4")
drop <- c("x06", "x08", "x12")
smooths <- c(setdiff(xx[1:16], drop), extras)
cols <- c(setdiff(xx, drop), extras, "lat", "lon")

load_frame <- function(path, training = FALSE) {
  q <- read.csv(path, header = FALSE, colClasses = "numeric")
  stopifnot(ncol(q) == 69L + training, all(is.finite(as.matrix(q))))
  names(q) <- c(cols, if (training) "y")
  out <- q[, c(smooths, "lat", "lon"), drop = FALSE]
  out$cover <- I(as.matrix(q[, xx[17:66], drop = FALSE]))
  if (training) out$y <- q$y
  out
}

train <- load_frame("train.csv", TRUE)
query <- load_frame("query.csv")
eq <- paste0("y ~ ", paste(sprintf("s(%s)", smooths), collapse = " + "),
             " + cover + s(lat,lon,bs='sos',k=50)")
set.seed(0)
fit <- mgcv::gam(as.formula(eq), data = train, method = "REML", select = TRUE,
                 paraPen = list(cover = list(diag(50))), na.action = na.fail)
stopifnot(isTRUE(fit$converged), fit$outer.info$conv == "full convergence",
          all(is.finite(coef(fit))), length(fit$sp) == 36L)
p <- as.numeric(predict(fit, newdata = query, type = "response", na.action = na.fail))
stopifnot(length(p) == nrow(query), all(is.finite(p)))
writeLines(sprintf("%.17g", p), con = "pred.csv")

