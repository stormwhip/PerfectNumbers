"""Cold stdlib-only entrypoint for the Residual4 22-parent exponent-domain certificate."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from DomainCore import main

if __name__ == '__main__':
    main()
