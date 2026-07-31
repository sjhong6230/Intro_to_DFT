#!/bin/bash

QE="/home/sjhong6230/qe-7.5/bin"

for kgrid in {2..12..2}; do
cat > NaCl.scf.in << EOF
&control
  calculation = 'scf'
  prefix = 'NaCl'
  pseudo_dir = './pseudo'
  outdir = './tmp'
  tstress = .true.
  tprnfor = .true.
/

&system
  ibrav = 0
  nat = 2
  ntyp = 2
  ecutwfc = 80
  occupations = 'fixed'
/

&electrons
  electron_maxstep = 200
  mixing_beta = 0.3
  conv_thr = 1.0d-8
/

CELL_PARAMETERS angstrom
  0.0000000000  2.8451507381  2.8451507381
  2.8451507381  0.0000000000  2.8451507381
  2.8451507381  2.8451507381  0.0000000000

ATOMIC_SPECIES
  Na  22.98976928  Na.upf
  Cl  35.45000000  Cl.upf

ATOMIC_POSITIONS crystal
  Na  0.0000000000  0.0000000000  0.0000000000
  Cl  0.5000000000  0.5000000000  0.5000000000

K_POINTS automatic
  $kgrid $kgrid $kgrid 0 0 0
EOF

  mpirun -np 2 $QE/pw.x -in NaCl.scf.in > NaCl.scf.out
  energy=`grep ! NaCl.scf.out | tail -1 | awk '{print $5}'`
  echo $kgrid $energy >> kgrid_convergence.dat
  rm -r ./tmp
done
