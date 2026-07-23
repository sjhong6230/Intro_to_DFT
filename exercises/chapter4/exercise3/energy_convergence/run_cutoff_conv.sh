#!/bin/bash

QE="/home/sjhong6230/qe-7.5/bin"  # Quantum ESPRESSO 설치 경로를 지정해주세요.

for cutoff in {20..160..20}; do
cat > C.scf.in << EOF
&control
  calculation = 'scf'
  prefix = 'C'
  pseudo_dir = './pseudo'
  outdir = './temp'
  verbosity = 'high'
  tprnfor = .true.
  tstress = .true.
/

&system
  ibrav = 4
  celldm(1) = 4.65000000
  celldm(3) = 10.00000000
  nat = 2
  ntyp = 1
  ecutwfc = $cutoff
  occupations = 'smearing'
  smearing = 'mp'
  degauss = 0.01
/

&electrons
  electron_maxstep = 300
  mixing_beta = 0.1
  conv_thr = 1.0e-8
/

ATOMIC_SPECIES
  C   12.000   C.upf

ATOMIC_POSITIONS crystal
  C   0.00000000  0.00000000  0.00000000
  C   0.33333333  0.66666667  0.00000000

K_POINTS automatic
  12 12 1 0 0 0
EOF

mpirun -np 2 $QE/pw.x -in C.scf.in > C.scf.out
energy=`grep ! C.scf.out | awk '{print $5}'`
echo $cutoff $energy >> cutoff_convergence.dat
rm -r ./temp

done