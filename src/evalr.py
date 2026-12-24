"""The ranking model and the bootstrap (Efron 1979) over tablet groups. Sources of the methods: LITERATURE.md."""

import warnings

warnings.filterwarnings("ignore")
import numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler


def fit(rows):
    """rows = [(X, y)] per query. All true partners plus 150 random wrong candidates per query; logistic regression (Cox 1958) and boosted trees (Friedman 2001)."""
    rg = np.random.default_rng(0)
    sub = [(x[k], y[k]) for x, y in rows for k in [np.concatenate([np.where(y)[0], rg.permutation(np.where(~y)[0])[:150]])]]
    X = np.vstack([x for x, _ in sub])
    y = np.concatenate([y for _, y in sub]).astype(int)
    return make_pipeline(StandardScaler(), LogisticRegression(C=0.03, max_iter=500)).fit(X, y), [
        HistGradientBoostingClassifier(
            max_iter=120,
            learning_rate=0.05,
            max_leaf_nodes=7,
            min_samples_leaf=40,
            l2_regularization=10,
            max_features=0.5,
            random_state=s,
            early_stopping=False,
        ).fit(X, y)
        for s in range(3)
    ]


def score(model, X):
    z = lambda v: (v - v.mean()) / (v.std() + 1e-9)
    lr, trees = model
    return z(lr.decision_function(X)) + z(sum(m.decision_function(X) for m in trees))


def boot(g, n=3000, seed=0):
    """Bootstrap weights that resample whole tablet groups, not single queries."""
    u, inv = np.unique(g, return_inverse=True)
    return np.random.default_rng(seed).multinomial(len(u), np.ones(len(u)) / len(u), n)[:, inv]
