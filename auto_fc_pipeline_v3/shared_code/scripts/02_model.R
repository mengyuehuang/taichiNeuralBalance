# One random-intercept model per resolution, averaging order and partition.
library(nlme)
script <- sub("^--file=", "", grep("^--file=", commandArgs(FALSE), value = TRUE))
setwd(file.path(dirname(normalizePath(script)), "../../output"))
options(contrasts = c("contr.sum", "contr.poly"))
d <- read.csv("outcomes.csv")
d$id <- factor(d$id)
d$group <- factor(d$group, levels = c("Young", "Older", "TaiChi"))
d$cond <- factor(d$cond, levels = c("NP", "P"))
d$band <- factor(d$band, levels = c("alpha", "beta"))
stopifnot(nrow(d) == 1632, !anyNA(d))
results <- diagnostics <- coefficients <- list()
for (i in split(d, interaction(d$nodes, d$order, d$partition))) {
  stopifnot(nrow(i) == 204, all(table(i$id, i$cond, i$band) == 1))
  key <- paste(i$nodes[1], i$order[1], i$partition[1], sep = "_")
  fit <- lme(Q ~ cond * band * group, random = ~1 | id, data = i, method = "REML")
  a <- anova(fit, type = "marginal")
  residuals <- resid(fit, type = "normalized")
  results[[key]] <- data.frame(
    model = key, term = rownames(a), a,
    rsd = as.numeric(VarCorr(fit)[1, 2]), sigma = fit$sigma,
    SW = shapiro.test(residuals)$p.value
  )
  diagnostics[[key]] <- data.frame(
    model = key, id = i$id, cond = i$cond, band = i$band, group = i$group,
    fitted = fitted(fit), resid = residuals,
    intercept = ranef(fit)[as.character(i$id), 1]
  )
  z <- summary(fit)$tTable
  coefficients[[key]] <- data.frame(model = key, term = rownames(z), z)
}
write.csv(do.call(rbind, results), "model.csv", row.names = FALSE)
write.csv(do.call(rbind, diagnostics), "diagnostics.csv", row.names = FALSE)
write.csv(do.call(rbind, coefficients), "coefficients.csv", row.names = FALSE)
