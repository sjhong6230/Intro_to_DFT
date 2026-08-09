# 밀도 범함수 이론 입문: 이론과 실습

밀도 범함수 이론(density functional theory, DFT)의 이론적 기초와 계산 실습을 함께 다루는 한국어 교재 저장소이다. Bloch 정리와 Kohn--Sham 형식에서 출발하여 평면파·pseudopotential 계산, 구조 최적화와 포논, DFT+$U$, Berry phase, Wannier 함수와 Wannier interpolation까지 단계적으로 전개한다.

## 저장소 구성

- `TEX/`: 교재의 LaTeX 원고, 참고문헌, 그림과 조판 설정
- `exercises/`: 장별 Jupyter Notebook, pseudopotential과 검증용 결과
- `output/pdf/`: 검수와 컴파일을 마친 배포용 PDF

세부 빌드 방법과 실습 파일 규약은 각각 [`TEX/README.md`](TEX/README.md)와 [`exercises/README.md`](exercises/README.md)를 참고한다.

## 빠른 시작

LaTeX 교재는 TeX Live 2025와 `latexmk`를 기준으로 검증하였다.

```bash
cd TEX
latexmk -pdf -interaction=nonstopmode -file-line-error Intro_to_DFT.tex
```

실습은 각 exercise 디렉터리에서 Jupyter를 시작하고 해당 Notebook을 위에서 아래로 실행한다. 계산 프로그램의 경로, MPI process 수, pseudopotential 경로와 `RUN_CALCULATIONS` 설정을 먼저 확인해야 한다.

## 재현성 원칙

- 재현에 필요한 원본은 LaTeX 원고, Notebook과 `pseudo/`의 UPF 파일이다.
- 계산 중 생성되는 입력·출력과 scratch 디렉터리는 Git에서 제외한다.
- `results/`에는 본문 재현과 빠른 검토에 필요한 대표 수치 자료와 그림만 둔다.
- 정량적 연구에 사용할 때에는 cutoff, $k$/$q$ mesh, smearing, SCF threshold와 Wannier window를 목표 물성에 대해 다시 수렴시켜야 한다.

## Pseudopotential 주의사항

UPF 파일의 교환--상관 범함수, 상대론적 처리와 valence configuration은 파일 header에서 확인해야 한다. 각 pseudopotential에는 원 배포처의 라이선스와 인용 조건이 적용될 수 있으므로 재배포 또는 연구 활용 전에 이를 별도로 확인한다.
