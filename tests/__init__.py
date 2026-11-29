import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CORE_ROOT = Path(
    os.environ.get("FOURIER_GRX_ROOT", ROOT.parent / "fourier-grx")
).resolve()
OFFLINE_CONFIG = CORE_ROOT / "config" / "m4l" / "config_M4L_T2_offline.yaml"

if OFFLINE_CONFIG.exists() and "fourier_core.config.fi_config" not in sys.modules:
    sys.argv = [sys.argv[0], "--config", str(OFFLINE_CONFIG)]

if "fourier_core.config.fi_config" in sys.modules:
    from fourier_core.config.fi_config import gl_config

    if gl_config.parameters.get("device_connected") is not False:
        raise RuntimeError(
            "Safety check failed: the test suite must run with "
            f"device_connected=false ({OFFLINE_CONFIG})."
        )
