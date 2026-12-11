# FJ 재현 자료

판정은 FJ_review_ko.md, 실측은 results/에 있습니다. pin_verification.json은 요청서의 SHA-256 및 Git 파일 객체와 로컬 입력의 대조 기록입니다. SHA256SUMS에는 이 목록 자체를 제외한 모든 ZIP 항목의 SHA-256이 있습니다.

재현에는 커밋 07ba98dae4cc6b41a3f05adcca3167122cb9fc6e의 소스, 로컬 Linux의 Bash, Python, NumPy, SciPy, ASE와 테스트용 dftd3가 필요합니다. 아래 REPO는 해당 소스의 절대경로입니다. 빈 재현 폴더에서 실행하십시오. 테스트용 계산기 및 가짜 스케줄러 명령만 사용합니다. 생산 계산값·현장 접속 정보·원본 실행 로그는 증거 파일에 포함하지 않았습니다. 소스의 합성 시험 상수와 구조 개수는 보존했습니다.

```sh
python scripts/fj_v1_probes.py --repo "$REPO" --json v1.json
python scripts/fj_sweep_probes.py "$REPO" --out sweep.json
python scripts/fj_coupling.py "$REPO" --output coupling.json
python scripts/fj_operations.py "$REPO" operations.json
python scripts/fj_fresh_planes.py "$REPO" fresh_planes.json
```

보관 QE 7.4.1 입력·출력도 대조하려면 세 번째 명령에 `--archives <01_d00p00 및 15_d10p00의 .in/.out이 있는 폴더>`를 추가하십시오. 원문 FG 스크립트는 위 세 번째 명령에서 리포의 보관본을 변경 없이 실행합니다. 이 스크립트는 옛 취약 동작을 전제하므로 첫 거부에서 종료 1이 나오는 것이 이번 관측입니다.

기본 네 시험은 해당 커밋의 `tools/wad/`에서 각각 `python gb_csl_bicrystal.py --selftest`, `python gb_theta_uma.py --selftest`, `bash test_run_gb_theta_uma_ibb.sh`, `bash watch_gb_theta_uma_ibb.sh --selftest`로 실행했습니다. 구조 개수는 `gb_csl_bicrystal.py counts --out <새 임시 폴더>`의 CSV와 리포에 봉인된 CSV를 바이트 단위로 비교했습니다. 실제 ibb 런타임은 이 재현의 대상 밖입니다.
