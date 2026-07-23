#!/bin/bash

QE="/home/sjhong6230/qe-7.5/bin"  # Quantum ESPRESSO 설치 경로를 지정해주세요.

for ik in {2..20..2}; do
cat > Al.scf.in << EOF
&control
  calculation = 'scf'
  prefix = 'Al'
  pseudo_dir = './pseudo'
  outdir = './temp'
  verbosity = 'high'
  tprnfor = .true.
  tstress = .true.
/

&system
  ibrav = 2
  celldm(1) = 7.65000000
  nat = 1
  ntyp = 1
  ecutwfc = 80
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
  Al   26.98   Al.upf

ATOMIC_POSITIONS crystal
  Al   0.00000000  0.00000000  0.00000000

K_POINTS automatic
  $ik $ik $ik 0 0 0
EOF

mpirun -np 2 $QE/pw.x -in Al.scf.in > Al.scf.out
energy=`grep ! Al.scf.out | awk '{print $5}'`
echo $ik $energy >> kgrid_convergence.dat
rm -r ./temp


done