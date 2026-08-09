# 계산 실습

각 실습은 하나의 Jupyter Notebook을 중심으로 구성된다. Notebook이 입력 파일 생성, 외부 프로그램 실행, 출력 분석과 그림 저장을 담당하므로 별도의 shell script나 plotting script는 필요하지 않다.

## 디렉터리 규약

각 exercise 디렉터리에는 원칙적으로 다음 자료만 보관한다.

- `*.ipynb`: 실행 순서와 해설을 포함한 재현 가능한 계산 기록
- `pseudo/`: Notebook이 직접 참조하는 UPF pseudopotential
- `results/`: 본문 그림과 분석 전용 모드에 필요한 대표 결과

`work/`, `tmp/`, `convergence/`, `band/`, `FD/`, `PH/`, `w90/`와 같은 계산 중간 디렉터리는 Notebook이 필요할 때 다시 만든다. 대용량 wavefunction, charge-density, Wannier matrix와 restart 파일은 저장소에 포함하지 않는다.

## 실습 목록

| 장 | 실습 | Notebook | 주요 프로그램 |
|---|---|---|---|
| 4 | Si band structure | `chapter4/exercise1/Si_band_structure.ipynb` | Quantum ESPRESSO |
| 4 | Al band structure | `chapter4/exercise2/Al_band_structure.ipynb` | Quantum ESPRESSO |
| 4 | Graphene band/work function | `chapter4/exercise3/C_band_structure.ipynb` | Quantum ESPRESSO |
| 4 | BCC Fe magnetism | `chapter4/exercise4/Fe_magnetism.ipynb` | Quantum ESPRESSO |
| 4 | BCC Fe SOC/MAE | `chapter4/exercise5/Fe_SOC_MAE.ipynb` | Quantum ESPRESSO |
| 6 | BaTiO3 relaxation | `chapter6/exercise1/BaTiO3_relaxation.ipynb` | Quantum ESPRESSO |
| 6 | Diamond lattice optimization | `chapter6/exercise2/C_lattice_optimization.ipynb` | Quantum ESPRESSO |
| 6 | BCC Fe phonon/elasticity | `chapter6/exercise3/Fe_phonon_elasticity.ipynb` | Quantum ESPRESSO, Phonopy |
| 6 | NaCl polar phonon | `chapter6/exercise4/NaCl_polar_phonon.ipynb` | Quantum ESPRESSO, Phonopy |
| 7 | NiO DFT+$U$ | `chapter7/NiO_DFT_U.ipynb` | Quantum ESPRESSO |
| 10 | Si Wannier interpolation | `chapter10/exercise1/Si_wannierberri.ipynb` | Quantum ESPRESSO, Wannier90, WannierBerri |
| 10 | Fe Berry response | `chapter10/exercise2/Fe_wannierberri.ipynb` | Quantum ESPRESSO, Wannier90, WannierBerri |
| 10 | Pt spin Hall response | `chapter10/exercise3/Pt_spin_hall.ipynb` | Quantum ESPRESSO, Wannier90, WannierBerri |

## 실행 전 점검

1. exercise 디렉터리를 현재 작업 디렉터리로 하여 Notebook을 연다.
2. `QE_BIN`, `W90_BIN`, MPI process 수와 `RUN_CALCULATIONS` 값을 확인한다.
3. `pseudo/`의 파일명과 Notebook 입력의 `ATOMIC_SPECIES`가 일치하는지 확인한다.
4. 실제 연구 계산에서는 교재의 실습용 매개변수를 그대로 사용하지 말고 관심 물성에 대해 수렴 시험을 다시 수행한다.

Python 쪽에서는 Jupyter, NumPy와 Matplotlib이 기본적으로 필요하며, 실습에 따라 Phonopy, WannierBerri, Ray, spglib 등이 추가로 필요하다.
