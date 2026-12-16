export const meta = {
  name: 'topic-loop-round',
  description: '주제 순환 루프 1라운드: 후보 20개 생성·1차 채점 → 반박 검수 → (3라운드마다) 전체 재심',
  phases: [{ title: 'Generate' }, { title: 'Attack' }, { title: 'Review' }],
}
const A = args
const COMMON = `저장소 루트 /home/user/product-lecture-builder. 먼저 data/topic_rounds/spec.md(운영자 지시 원문: 관문 G1~G6, 자기검열, 훅 규칙, 제외 규칙, 숫자 규칙, 사유코드)를 Read로 전부 읽고 그대로 따른다. CLAUDE.md 8번 규칙(효능 단정 금지, 출처 없는 수치 금지, 반대 근거)도 지킨다. 파일은 수정하지 말고 읽기만 한다(장부 기록은 메인 세션이 한다). 숫자는 WebSearch/WebFetch로 확인한 것만, 출처 URL을 붙인다. kca.go.kr, consumer.go.kr, korea.kr, law.go.kr, instagram, threads 는 막혀 있다: 우회하지 말고 '보도1곳(미확인)' 등으로 적는다. 모든 텍스트는 한국어.`
const GATES = { type: 'array', items: { type: 'integer', minimum: 0, maximum: 2 }, minItems: 6, maxItems: 6 }
const CAND = { type: 'object', properties: {
  tmp: { type: 'string' }, origin: { type: 'string', enum: ['AI', '운영자'] }, track: { type: 'string', enum: ['A', 'B'] },
  topic: { type: 'string' }, myth: { type: 'string', description: '통념 문장' }, fact: { type: 'string' }, action: { type: 'string' },
  benefit: { type: 'string', description: '혜택 숫자(출처 있는 것만, 없으면 "숫자 없음")' }, hook: { type: 'string', description: '15자 이내' },
  hook_type: { type: 'string', enum: ['손실형', '잭팟형', '금지형', '비밀형'] }, target: { type: 'string', description: '적용대상' },
  urls: { type: 'array', items: { type: 'string' } }, verify: { type: 'string', enum: ['원문확인', '보도2곳일치', '보도1곳(미확인)'] },
  gates: GATES, dup: { type: 'boolean' }, dup_of: { type: 'string' }, excluded: { type: 'boolean' },
  code: { type: 'string', description: '1차 판정 사유코드(통과면 K-, 탈락이면 가장 낮은 관문의 D-G, 중복 D-DUP, 제외 D-EXC)' },
  reason: { type: 'string', description: '30자 이내 1줄' }, memo: { type: 'string', description: '결정메모/아까운 점(없으면 빈 문자열)' } },
  required: ['tmp','origin','track','topic','myth','fact','action','benefit','hook','hook_type','target','urls','verify','gates','dup','dup_of','excluded','code','reason','memo'] }
const GEN = { type: 'object', properties: { candidates: { type: 'array', items: CAND } }, required: ['candidates'] }
const ATK = { type: 'object', properties: { attack: { type: 'array', items: { type: 'object', properties: {
  tmp: { type: 'string' }, gates: GATES, drop: { type: 'boolean' }, code: { type: 'string' }, reason: { type: 'string' }, memo: { type: 'string' },
  a1: { type: 'string' }, a2: { type: 'string' }, a3: { type: 'string' }, a4: { type: 'string' },
  verify: { type: 'string', enum: ['원문확인', '보도2곳일치', '보도1곳(미확인)'] }, target: { type: 'string' },
  breadth: { type: 'integer', minimum: 0, maximum: 2 }, hook_strength: { type: 'integer', minimum: 1, maximum: 5 },
  keep_code: { type: 'string' }, keep_reason: { type: 'string' }, compressed: { type: 'string', description: '훅 + 행동 + 숫자 한 줄' },
  win_line: { type: 'string', description: '이 주제가 강한 이유 한 줄(패턴용)' } },
  required: ['tmp','gates','drop','code','reason','memo','a1','a2','a3','a4','verify','target','breadth','hook_strength','keep_code','keep_reason','compressed','win_line'] } } }, required: ['attack'] }
phase('Generate')
const op = (A.opIdeas || []).length ? `\n추가로 운영자가 던진 아이디어도 출처=운영자로 같은 관문으로 채점해 candidates에 넣어라(점수 올려 주지 말 것): ${JSON.stringify(A.opIdeas)}` : ''
const g = await agent(`${COMMON}\n\n라운드 ${A.round}. 구역 ${A.zone} "${A.zoneName}" × 방법 ${A.method} "${A.methodName}". ${A.sub || ''}\n이 조합으로 후보 주제 정확히 20개를 만든다(tmp는 c01~c20). 방법의 검색어 틀대로 실제로 검색해서 출발하라.\n중복 확인: data/topic_rounds/existing_topics.txt 와 data/topic_rounds/ideas.csv(이전 라운드 후보)를 읽고, 같은 소재면 dup=true, dup_of에 무엇과 겹치는지. 중복이라도 행은 남기니 candidates에 넣는다.\n제외 규칙 해당이면 excluded=true(행은 남김). 물건을 사야 혜택이면 track=B.\n관문 G1~G6을 calibration 예처럼 엄격하게 채점(애매하면 낮게). 지금까지 배운 패턴(참고만, 관문은 바꾸지 말 것): ${JSON.stringify(A.patterns)}\n현재 챔피언(이들과 같은 소재면 중복): ${JSON.stringify(A.champions)}${op}`, { label: `gen:R${A.round}`, phase: 'Generate', schema: GEN })
const cands = g ? g.candidates : []
const passed = cands.filter(c => !c.dup && !c.excluded && c.track === 'A' && c.gates.reduce((a, b) => a + b, 0) >= 10 && Math.min(...c.gates) > 0)
log(`R${A.round}: 생성 ${cands.length}, 1차 통과 ${passed.length}`)
let atk = { attack: [] }
if (passed.length) {
  phase('Attack')
  atk = await agent(`${COMMON}\n\n라운드 ${A.round}의 1차 통과 후보를 spec.md [1] attack 으로 깨 본다. 너는 이 후보들을 떨어뜨리려는 검수자다. 각 후보마다 직접 검색해서:\nA1 조건(통신사·기종·지역·연령 한정?) → target에 적고 좁으면 G3 재채점\nA2 유명세(최근 1년 대형 계정·방송·기사에서 같은 팁? 있으면 G2=1)\nA3 부작용(보안 약화·보증 무효·약관 위반·과금 가능성 → drop=true, code D-A3)\nA4 숫자(출처 2곳 일치? verify 갱신. 훅 숫자와 본문 숫자가 다르거나 최대치만 골라 쓴 과장이면 감점)\n재채점 후 합계 10 미만이거나 0점 관문이 있으면 drop=true, code는 D-A번호(또는 D-G). 살아남으면 keep_code(K-), keep_reason(30자 이내), compressed(훅+행동+숫자), breadth(적용대상 넓이 0~2), hook_strength(1~5), win_line을 채운다. 떨어져도 모든 필드를 채운다(해당 없음이면 빈 문자열/1).\n후보: ${JSON.stringify(passed)}`, { label: `attack:R${A.round}`, phase: 'Attack', schema: ATK }) || { attack: [] }
}
let review = null
if (A.review) {
  phase('Review')
  review = await agent(`${COMMON}\n\nspec.md [2] full_review 를 수행한다. data/topic_rounds/ideas.csv, events.csv, state.json 을 읽어 지금까지의 '생존확정' 주제 전체(이번 라운드 후보도 참고: ${JSON.stringify(passed.map(c => ({ tmp: c.tmp, topic: c.topic, hook: c.hook, gates: c.gates })))} / 반박 결과: ${JSON.stringify(atk.attack.map(a => ({ tmp: a.tmp, drop: a.drop, gates: a.gates })))})를 처음 보는 사람 눈으로 재채점한다. Q1~Q5를 모두 점검. 강등할 ID(T-xxxx, 장부에 이미 있는 것만)는 demote에 사유코드(D-...)와 30자 이내 사유. 한 구역이 생존작의 50% 이상이면 rest_zones에 구역 번호. md는 review 결과 10줄 이내 마크다운. learned는 '이번 묶음에서 배운 것' 정확히 3줄.`, { label: `review:R${A.round}`, phase: 'Review', schema: { type: 'object', properties: {
    demote: { type: 'array', items: { type: 'object', properties: { ID: { type: 'string' }, total: { type: 'integer' }, code: { type: 'string' }, reason: { type: 'string' }, memo: { type: 'string' } }, required: ['ID','code','reason','memo'] } },
    rest_zones: { type: 'array', items: { type: 'integer' } }, md: { type: 'string' }, learned: { type: 'array', items: { type: 'string' } } }, required: ['demote','rest_zones','md','learned'] } })
}
return { round: A.round, zone: A.zone, method: A.method, candidates: cands, attack: atk.attack, review }