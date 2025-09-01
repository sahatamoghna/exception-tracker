from .cbgbank_tracker import CbgBankTracker
from .ubabank_tracker import UbaBankTracker
from .gtbank_tracker import GtBankTracker 
from .fidelity_tracker import FidelityTracker
from .mtn_tracker import MtnTracker
from .terrapay_tracker import TerrapayTracker
from .telecel_tracker   import TelecelTracker
from .ripple_net_tracker import RippleNetTracker
from .sasapay_tracker   import SasapayTracker 
from .rafiki_tracker    import RafikiTracker 
from .ghipps_tracker    import GhippsTracker
from .gt_tracker import GtTracker
from .payaza_tracker import PayazaTracker
from .gcb_tracker import GCBTracker

BANK_TRACKERS = {
    "cbgbank": CbgBankTracker,
    "ubabank": UbaBankTracker,
    "gtbank": GtBankTracker,
    "fidelity": FidelityTracker,
    "mtn":       MtnTracker,    
    "terrapay": TerrapayTracker,
    "telecel":   TelecelTracker,
    "ripple net": RippleNetTracker,
    "ripplenet":  RippleNetTracker, #alias
    "sasapay":   SasapayTracker,
    "rafiki":    RafikiTracker,
    "ghipps":    GhippsTracker,
    "payaza": PayazaTracker,
    "gt": GtTracker,
    "gcb": GCBTracker
}

