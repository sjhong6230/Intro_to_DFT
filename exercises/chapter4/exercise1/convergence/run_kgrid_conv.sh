#!/bin/bash

QE="/home/sjhong6230/qe-7.5/bin"  # Quantum ESPRESSO 설치 경로를 지정해주세요.

for ik in {2..16..2}; do
cat > Si.scf.in << EOF
&control
  calculation = 'scf'
  prefix = 'Si'
  pseudo_dir = './pseudo'
  outdir = './temp'
  verbosity = 'high'
  tprnfor = .true.
  tstress = .true.
/

&system
  ibrav = 2
  celldm(1) = 10.18000000
  nat = 2
  ntyp = 1
  ecutwfc = 80
  occupations = 'fixed'
/

&electrons
  electron_maxstep = 300
  mixing_beta = 0.1
  conv_thr = 1.0e-8
/

ATOMIC_SPECIES
  Si   28.085   Si.upf

ATOMIC_POSITIONS crystal
  Si   0.00000000  0.00000000  0.00000000
  Si   0.25000000  0.25000000  0.25000000

K_POINTS automatic
  $ik $ik $ik 0 0 0
EOF

mpirun -np 2 $QE/pw.x -in Si.scf.in > Si.scf.out
energy=`grep ! Si.scf.out | awk '{print $5}'`
echo $ik $energy >> kgrid_convergence.dat
rm -r ./temp

done