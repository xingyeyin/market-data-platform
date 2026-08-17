from .fund import FundCollector
from .steam import SteamCollector

COLLECTORS = {
    "steam": SteamCollector,
    "fund": FundCollector,
}
