from pathlib import Path
import unreal as u
r=Path(u.Paths.project_dir())
exec((r/'Scripts/VerifyL2WarmLighting.py').read_text())
exec((r/'Scripts/CaptureL2RetroWarm.py').read_text())
