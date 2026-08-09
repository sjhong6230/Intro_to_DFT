# LaTeX 원고와 빌드

`Intro_to_DFT.tex`가 교재 전체의 진입점이다. `chapter1/`--`chapter10/`과 `appendix1/`의 원고를 순서대로 포함하고, `references.bib`에서 참고문헌을 생성한다.

## 요구 사항

- TeX Live 2025 또는 이에 준하는 배포판
- `latexmk`, pdfLaTeX, BibTeX
- 한국어 조판을 위한 `kotex`

## 컴파일

이 디렉터리에서 다음 명령을 실행한다.

```bash
latexmk -pdf -interaction=nonstopmode -file-line-error Intro_to_DFT.tex
```

`latexmk`가 pdfLaTeX와 BibTeX를 필요한 횟수만큼 호출한다. 배포 전에는 log에서 다음 항목을 확인한다.

- `Overfull \hbox`와 잘린 본문·수식
- 정의되지 않은 citation 또는 cross-reference
- 중복 label과 PDF destination
- 그림, 표, 코드 listing의 페이지 경계와 가독성

보조 파일은 다음 명령으로 정리한다.

```bash
latexmk -c Intro_to_DFT.tex
```

작업용 `TEX/Intro_to_DFT.pdf`는 Git에서 제외하며, 검수된 배포본만 `output/pdf/Intro_to_DFT.pdf`에 보관한다.
