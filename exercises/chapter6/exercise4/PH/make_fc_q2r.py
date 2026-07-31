#!/usr/bin/env python3

import sys
from phonopy.interface.qe import PH_Q2R, read_pwscf

cell, _ = read_pwscf(sys.argv[1])
q2r = PH_Q2R(sys.argv[2])
q2r.run(cell)
q2r.save()

