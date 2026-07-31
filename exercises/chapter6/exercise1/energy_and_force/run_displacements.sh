#!/bin/bash

QE="/home/sjhong6230/qe-7.5/bin"  # Quantum ESPRESSO 설치 경로를 지정해주세요.

for i in {0..20}; do
disp=`bc -l <<< "0.5+$i*0.0025"`
cat > BaTiO3.scf.in << EOF
&control
  calculation = 'scf'
  prefix = 'BaTiO3'
  outdir = './temp'
  pseudo_dir = './pseudo'
  tstress = .false.
  tprnfor = .true.
/

&system
  ibrav = 0
  nat = 5
  ntyp = 3
  ecutwfc = 80
  occupations = 'fixed'
/

&electrons
  conv_thr = 1.0d-8
  electron_maxstep = 200
  mixing_beta = 0.1
/

ATOMIC_SPECIES
  Ba  137.327  Ba.upf
  Ti   47.867  Ti.upf
  O    15.999  O.upf

CELL_PARAMETERS angstrom
  4.00000000  0.00000000  0.00000000
  0.00000000  4.00000000  0.00000000
  0.00000000  0.00000000  4.00000000

ATOMIC_POSITIONS crystal
  Ba  0.00000000  0.00000000  0.00000000
  Ti  0.50000000  0.50000000  $disp
  O   0.50000000  0.50000000  0.00000000
  O   0.50000000  0.00000000  0.50000000
  O   0.00000000  0.50000000  0.50000000

K_POINTS automatic
  4 4 4 0 0 0
EOF

mpirun -np 2 $QE/pw.x -in BaTiO3.scf.in > BaTiO3.scf.out
energy=`grep ! BaTiO3.scf.out | awk '{print $5}'`
force=`grep force BaTiO3.scf.out | head -n 2 | tail -n 1 | awk '{print $9}'`
echo $disp $energy $force >> displacement.dat
rm -r ./temp

done