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
  ibrav = 2
  celldm(1) = 6.74000000
  nat = 2
  ntyp = 1
  ecutwfc = $cutoff
  occupations = 'fixed'
/

&electrons
  electron_maxstep = 300
  mixing_beta = 0.1
  conv_thr = 1.0e-8
/

ATOMIC_SPECIES
  C   12.011   C.upf

ATOMIC_POSITIONS crystal
  C   0.00000000  0.00000000  0.00000000
  C   0.25000000  0.25000000  0.25000000

K_POINTS automatic
  12 12 12 0 0 0
EOF

mpirun -np 2 $QE/pw.x -in C.scf.in > C.scf.out
energy=`grep ! C.scf.out | awk '{print $5}'`
stress=`grep kbar C.scf.out | head -n 1 | awk '{print $6}'`
echo $cutoff $energy $stress >> cutoff_convergence.dat
rm -r ./temp

done