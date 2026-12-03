import atexit
import curses
import sys

DEFAULT_CNORM = b"\x1b[?25h"
def get_cnorm():
    try:
        cnorm = curses.tigetstr("cnorm")
        # cnorm isn't defined, fallback to the default.
        if cnorm is None:
            return DEFAULT_CNORM
        return cnorm
    except:
        # Couldn't query terminfo for whatever reason, fallback to the default.
        # Most likely caused by setupterm(3) not being called, but that's not RLO's responsability.
        return DEFAULT_CNORM

class AtexitCleanup():
    def __init__(self):
        self._CNORM = get_cnorm().decode("ascii")
        self._STDOUT = sys.__stdout__

        atexit.register(self.cleanup)

    def cleanup(self):
        try:
            self._STDOUT.write(self._CNORM)
            self._STDOUT.flush()
        except:
            pass

