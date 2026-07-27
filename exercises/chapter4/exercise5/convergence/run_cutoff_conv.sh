#!/bin/bash

QE="/home/sjhong6230/qe-7.5/bin"  # Quantum ESPRESSO 설치 경로를 지정해주세요.

for cutoff in {20..160..20}; do
cat > Fe.scf.in << EOF
&control
  calculation = 'scf'
  prefix = 'Fe'
  pseudo_dir = './pseudo'
  outdir = './temp'
  verbosity = 'high'
  tprnfor = .true.
  tstress = .true.
/

&system
  ibrav = 3
  celldm(1) = 5.42000000
  nat = 1
  ntyp = 1
  ecutwfc = $cutoff
  occupations = 'smearing'
  smearing = 'mp'
  degauss = 0.01
  noncolin = .true.
  lspinorb = .true.
  starting_magnetization(1) = 0.1
  angle1(1) = 0.0
  angle2(1) = 0.0
/

&electrons
  electron_maxstep = 300
  mixing_beta = 0.1
  conv_thr = 1.0e-8
/

ATOMIC_SPECIES
  Fe   55.845   Fe.upf

ATOMIC_POSITIONS crystal
  Fe   0.00000000  0.00000000  0.00000000

K_POINTS automatic
  12 12 12 0 0 0
EOF

mpirun -np 2 $QE/pw.x -in Fe.scf.in > Fe.scf.out
energy=`grep ! Fe.scf.out | awk '{print $5}'`
echo $cutoff $energy >> cutoff_convergence.dat
rm -r ./temp

done