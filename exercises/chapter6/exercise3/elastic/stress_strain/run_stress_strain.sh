#!/bin/bash

QE="/home/sjhong6230/qe-7.5/bin"  # Quantum ESPRESSO 설치 경로를 지정해주세요.

for kind in uniaxial shear; do
for strain in -0.010 -0.005 0.000 0.005 0.010; do
half=2.7100000000

if [ "$kind" = "uniaxial" ]; then
  x1=`bc -l <<< "($half)*(1.0+($strain))"`
  y1=$half
  x2=`bc -l <<< "-($half)*(1.0+($strain))"`
  y2=$half
  x3=$x2
  y3=-$half
else
  x1=`bc -l <<< "($half)*(1.0+($strain)/2.0)"`
  y1=$x1
  x2=`bc -l <<< "($half)*(-1.0+($strain)/2.0)"`
  y2=`bc -l <<< "($half)*(1.0-($strain)/2.0)"`
  x3=`bc -l <<< "-($half)*(1.0+($strain)/2.0)"`
  y3=$x3
fi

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
  ibrav = 0
  nat = 1
  ntyp = 1
  ecutwfc = 80
  occupations = 'smearing'
  smearing = 'mp'
  degauss = 0.01
  nspin = 2
  starting_magnetization(1) = 0.1
/

&electrons
  electron_maxstep = 300
  mixing_beta = 0.1
  conv_thr = 1.0e-10
/

CELL_PARAMETERS bohr
  $x1  $y1   $half
  $x2  $y2   $half
  $x3  $y3   $half

ATOMIC_SPECIES
  Fe  55.845  Fe.upf

ATOMIC_POSITIONS crystal
  Fe  0.00000000  0.00000000  0.00000000

K_POINTS automatic
  8 8 8 0 0 0
EOF

mpirun -np 2 $QE/pw.x -in Fe.scf.in > Fe.scf.out
Pxx=`grep -A3 "total   stress" Fe.scf.out | tail -n 3 | head -n 1 | awk '{print $1}'`
Pxy=`grep -A3 "total   stress" Fe.scf.out | tail -n 3 | head -n 1 | awk '{print $2}'`
Pxz=`grep -A3 "total   stress" Fe.scf.out | tail -n 3 | head -n 1 | awk '{print $3}'`
Pyx=`grep -A3 "total   stress" Fe.scf.out | tail -n 2 | head -n 1 | awk '{print $1}'`
Pyy=`grep -A3 "total   stress" Fe.scf.out | tail -n 2 | head -n 1 | awk '{print $2}'`
Pyz=`grep -A3 "total   stress" Fe.scf.out | tail -n 2 | head -n 1 | awk '{print $3}'`
Pzx=`grep -A3 "total   stress" Fe.scf.out | tail -n 1 | head -n 1 | awk '{print $1}'`
Pzy=`grep -A3 "total   stress" Fe.scf.out | tail -n 1 | head -n 1 | awk '{print $2}'`
Pzz=`grep -A3 "total   stress" Fe.scf.out | tail -n 1 | head -n 1 | awk '{print $3}'`

echo "$kind $strain $Pxx $Pxy $Pxz $Pyx $Pyy $Pyz $Pzx $Pzy $Pzz" >> stress_strain.dat
rm -r ./temp

done
done
