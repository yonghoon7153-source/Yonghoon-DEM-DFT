---
title: LLM Wiki Pattern
description: "Karpathy 식 LLM 위키: 불변 raw 층, YAML 메타데이터를 단 컴파일 페이지, wikilink 그래프, mothership/satellite 구조"
created: 2026-08-11
updated: 2026-12-24
type: concept
tags: [wiki, tooling]
sources: [raw/transcripts/2026-08-11-llm-wiki-lecture-kist.md, raw/transcripts/kit-provenance-260730.md]
confidence: medium
explored: false
verificationStatus: verified
verifiedAt: 2026-12-24
verifiedBy: agent
model: claude-fable-5
effort: high
claimType: definition
evidenceScope: multi-source-mixed
---

# LLM Wiki Pattern

에이전트가 컴파일러·사서 역할을 하는 로컬 지식 베이스 패턴 (Karpathy 의 LLM wiki
아이디어 → 커맨드스페이스 구요한의 Obsidian 구현·킷). 이 위키 자체가 그 인스턴스다.

## 핵심 아이디어 (강의에서)
- **왜 로컬에 모으는가**: 웹서치가 아니라, 내가 **관심을 표시한** 지식의 캡처가
  목적 — 사람의 관심(휴먼 바이어스)을 에이전트가 알게 하는 층. 스트레치드 골
  (조금 더 뻗으면 닿는 학습 목표)의 전진기지.
- **3-Layer**: raw 불변 원본(출처 명시) / 컴파일된 위키 페이지 / 규칙(SCHEMA).
- **frontmatter = progressive disclosure**: 에이전트는 메타데이터(빙산의 일각)만
  먼저 훑고 필요한 페이지만 연다. 컨텍스트 윈도우 절약의 구조적 해법.
- **wikilink 그래프**: 페이지 하나의 주소만 줘도 연결된 지식이 소시지처럼 딸려
  읽힌다. vault 밖은 경로 링크로.
- **mothership / satellite**: AI 가 쓴 지식과 내가 쓴 지식을 vault 로 분리 (강의에서는
  내가 쓰는 메인 볼트가 mothership, 위키 볼트들이 satellite). 공용과 프로젝트 전용의
  분리와 프로젝트의 entity 1페이지 등록은 이 위키의 규칙이다 (`wiki/SCHEMA.md` · 등록 절차:
  [[new-project-kickoff]]).
- **provenance**: 에이전트 작성 페이지에 model/effort 를 기록 — 어떤 모델이 쓴
  지식인지 추적. 수집 시 목적 게이트("왜 모으는가")를 물어 맥락을 남긴다.
- **검색**: 벡터 DB · 그래프 DB 를 만드는 RAG 까지 가지 않아도 된다는 것이 출발점이다. 다만 강의자의
  쿼리에는 BM25 · 벡터 검색 · 가설 검증 방식 셋이 다 들어 있다.
- 논문의 수치·정의를 verbatim 재사용해야 하면 opt-in [[paper-ingest-mode]] (강의가 아니라 킷 릴리스
  노트에서 온 모드다 — 강의는 논문은 초록 정도만 넣는 쪽이고, 핵심 논문만 통째로 읽힐 수도 있다고 했다).

## 이 모노레포에서의 적응
킷 원본 대비: repo root `wiki/` 하위 배치, `wiki-` 접두 커맨드, cross-vault
참조를 절대경로 대신 repo-root 상대경로로, 연구 파이프라인 code identity 와의
경계 명시. 상세는 `wiki/README.md`. 첫 satellite: [[degradation-degeneracy]].

## 한계
- 전사 원본이 유튜브 자동 자막이라 고유명사 오류가 많다 (예: "카시" · "카파 씨" = Karpathy, "LRM 위키" = LLM 위키).
- ingest 는 토큰·시간 비용이 크다 — 강의도 정말 중요한 자료만 모으는 편이 좋다고 했다 (풀어 쓴 말).
