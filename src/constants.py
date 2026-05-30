"""Fixed MVP constants."""

SUPPORTED_TICKERS: tuple[str, ...] = (
    "AAPL", "MSFT", "NVDA", "AMZN", "META", "AVGO", "GOOGL", "GOOG", "TSLA", "COST",
    "NFLX", "AMD", "PEP", "ADBE", "CSCO", "TMUS", "QCOM", "INTU", "AMAT", "TXN",
    "BKNG", "ISRG", "AMGN", "HON", "CMCSA", "SBUX", "ADP", "GILD", "MDLZ", "LRCX",
    "ADI", "MU", "PANW", "REGN", "KLAC", "MELI", "SNPS", "CDNS", "MAR", "CRWD",
    "ORLY", "CSX", "ABNB", "PYPL", "NXPI", "PCAR", "FTNT", "ROST", "MNST", "TEAM",
)

DATA_UNAVAILABLE = "\ub370\uc774\ud130 \uc5c6\uc74c"

MANDATORY_DISCLAIMER = (
    "\uc774 \uba54\ubaa8\ub294 \ud22c\uc790 \ucd94\ucc9c\uc774 \uc544\ub2c8\uba70, "
    "\uacf5\uac1c \ub370\uc774\ud130 \uae30\ubc18\uc758 \uc815\ubcf4 \uc694\uc57d "
    "\ubc0f \uc758\uc0ac\uacb0\uc815 \ubcf4\uc870 \uc790\ub8cc\uc785\ub2c8\ub2e4."
)

FORBIDDEN_TERMS: tuple[str, ...] = (
    "strong buy",
    "outperform",
    "underperform",
    "buy",
    "sell",
    "hold",
    "\ub9e4\uc218",
    "\ub9e4\ub3c4",
    "\ubcf4\uc720",
    "\ucd94\ucc9c",
)
