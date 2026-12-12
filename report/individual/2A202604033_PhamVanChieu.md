# Báo cáo cá nhân · Day26 Release gate — Pham Van Chieu

## 1. Thông tin

- Họ tên: Pham Van Chieu
- MSSV: `2A202604033` (trùng `student.yaml`)
- Email: `chieupham1011@gmail.com`
- Repository: <https://github.com/pvchiu/K5-Track2-DAY26-PhamVanChieu-2A202604033-LLMOps-AgentOps-Release-Observability>
- Dataset version: `ds-3c17ab550a`
- Môi trường: Windows / Python 3.14

## 2. CP1 — Trace agent ADK

- Đã hoàn thành TODO 2–7 trong `src/part1_adk_tracing.py`.
- Bằng chứng: `submission/evidence/cp1-trace-example1.png`, `cp1-trace-named.png`, `cp1-trace-pipeline.png`, `cp1-trace-score.png`.
- Trace score `user-feedback=1`: `a51e85e9049b3ba16bd085ad8b12d551`.
- `run_async()` giữ OpenTelemetry context trong lúc agent chạy bất đồng bộ. Vì vậy các thuộc tính truyền bằng `propagate_attributes()` như tên trace, tags và metadata được gắn vào đúng span; vòng lặp đồng bộ `run()` không bảo đảm context đó được giữ xuyên suốt các lượt async.

## 3. CP2 — Release unit và baseline

- Digest v1: `sha256:417e8368e80dc27a`.
- Digest chỉ gồm các trường hành vi được pin: `model`, `params`, `prompt`, `tools`. Các trường mô tả như `name`, `description` và `commit_message` không làm digest đổi. Canonical JSON sắp xếp key nên digest không phụ thuộc thứ tự key.
- Baseline v1 trên 20 ticket: score `65.0%`; category `85.0%`; priority `65.0%`; escalate `45.0%`; json valid `100%`; tool error `0%`; p95 `1082.3 ms`; cost/item `$0.000064`.
- Field yếu nhất là `escalate` (`45.0%`). Hai trace minh họa:
  - T001 — trace `db18aab0c6abbf81ab90f38190613a6e`: output `escalate=true` nhưng nhãn đúng là `false`.
  - T006 — trace `056e18e34444b83848b97d3c036debc9`: output `escalate=true` nhưng nhãn đúng là `false`.
- Sửa `v1.yaml` sau khi đăng ký sẽ làm digest thực tế khác digest trong `registry.json`; CLI từ chối chạy production vì version phải bất biến. Muốn thay đổi phải tạo bundle/version mới.

## 4. CP3 — Eval gate

- Lần INCONCLUSIVE do thiếu mẫu (`--limit 10`): so baseline đầy đủ `submission/reports/rel-2f41937538-baseline.json` (`n=20`) với `submission/reports/eval-v1-417e8368.json` (`n=10`) → `INCONCLUSIVE` (`candidate.n dưới min_samples`, exit code `1`), lưu tại `submission/evidence/cp3-gate-inconclusive.txt`. (Ngoài ra, release `rel-606acaad25` cũng cho `INCONCLUSIVE` do `judge_coverage = 0.55 < 0.90` ở cả baseline và candidate, lưu tại `submission/reports/rel-606acaad25-gate.json`.)
- Lần thử bundle `scratch/v1-temp.yaml` (đổi `temperature` `0.2 → 0.3`, digest `sha256:f749318531a3be89`): so `rel-2f41937538-baseline.json` với `submission/reports/eval-v1-temp-f7493185.json` → `PASS` (đạt đủ 5 check: `json_valid_rate=1.0`, `tool_error_rate=0.0`, `score_drop=0.0`, `p95_latency_ratio=1.0`, `cost_ratio=1.0`), lưu tại `submission/evidence/cp3-gate-v1-temp.txt`. Vì `mock_llm` deterministic và việc đổi `temperature` nhỏ không làm thay đổi hành vi phân loại trên bộ 20 ticket này nên cả 5 check đều đạt.
- INCONCLUSIVE khác FAIL: INCONCLUSIVE nghĩa là chưa đủ mẫu/coverage để kết luận; FAIL nghĩa là đủ bằng chứng nhưng có check vi phạm. Vì vậy INCONCLUSIVE không được coi là PASS.
- `score_drop` được tính tương đối với baseline để bắt regression so với phiên bản production hiện tại. Với v1→v2, score tăng `65.0% → 80.0%`, nên `score_drop = -0.15` và đạt ngưỡng `≤ 0.02`.

## 5. CP4 — Candidate và phát hành

- `v2.yaml` bổ sung rule escalate rõ ràng, nhắm vào field yếu nhất `escalate`.
- Digest v2: `sha256:f6f7ba01ccc9a713`.

| Metric | v1 | v2 |
|---|---:|---:|
| score | 65.0% | 80.0% |
| category / priority / escalate | 85.0% / 65.0% / 45.0% | 85.0% / 65.0% / 90.0% |
| p95 latency | 1082.3 ms | 1102.3 ms |
| cost/item | $0.000064 | $0.000072 |

- Latency tăng `20.0 ms` (`1.85%`), thấp hơn giới hạn ratio `1.3`; cost tăng `12.5%`, thấp hơn giới hạn ratio `2.0`. Tool error vẫn `0%` và JSON valid `100%`.
- Release `rel-606acaad25` bị `paused` do timeout/coverage thấp; release `rel-2f41937538` đạt `PASS` và `promoted`. Hai report gate tương ứng đã được lưu trong `submission/reports/`.
- Audit chứng minh thứ tự `paused → promoted`. Production cuối cùng là v2.
- Trace cùng ticket T001: v1 `db18aab0c6abbf81ab90f38190613a6e`; v2 `178398e175f4f374779b24a92acde755`. v2 sửa được quyết định escalate của ticket này.
- Ảnh PR/Actions cần được bổ sung sau khi workflow chạy trên GitHub; repo đã có workflow `.github/workflows/eval-gate.yml`.

## 6. CP5 — Báo cáo sự cố hotfix

### Timeline

1. Hotfix v3 được tạo với digest `sha256:b3c06a4d62a6620d`.
2. `rel-04e8ff695c`: gate `FAIL`, action `blocked`; production vẫn v2.
3. `rel-438873a7ef`: override hợp lệ `emergency-promotion-v1`, ticket `INC-26001`, action `override-promoted`.
4. Regression được quan sát: tool error `100%`, priority `65% → 50%`, p95 `1102.3 → 2122.3 ms`.
5. `rel-9b16076330`: rollback label production về v2, action `rolled-back`, không rebuild/deploy code.

### Nguyên nhân gốc và bằng chứng

- Diff v2→v3 đổi tên tham số tool `order_id` thành `orderId`, không tương thích với tool lookup hiện tại.
- Gate fail ở: `tool_error_rate 1.0 > 0.05`, `score_drop 0.05 > 0.02`, `p95 ratio 1.9253 > 1.3`; cost ratio `1.0` vẫn đạt.
- Hai trace candidate: T001 `004c386739e3fc0feb2a1e5b5787c022`; T006 `76029404fa48ca043837f40979050d5b`.
- Nếu policy chỉ có ngưỡng tuyệt đối thì lỗi tool vẫn bị bắt bởi `tool_error_rate=100%`, nhưng regression score/latency cũng cần so với baseline để phát hiện suy giảm tương đối của release.
- Rollback chỉ đổi label từ v3 về version đã đăng ký v2, nên nhanh hơn rollback code và khôi phục đúng bundle đã biết là tốt. Cần registry, version đích, reason và incident ticket.
- Override phải giới hạn theo allow-list, bắt buộc reason + ticket, ghi audit, có thời hạn/phê duyệt và phải có hậu kiểm/rollback.
- Phòng ngừa: giữ schema tool ổn định, thêm contract test cho tên tham số, bắt buộc eval gate trước promote và không cho override thiếu ticket.
- Ảnh PR check đỏ cần bổ sung từ GitHub Actions; audit và report gate đã có trong repo.

## 7. Bonus

### B1 — Canary sticky

Đã cài `StickyRouter` và có 2 test riêng trong `tests/test_my_canary.py`. Assignment được lưu theo session: session đã ở canary vẫn ở canary khi đổi tỷ lệ; sau `abort()`, session mới đi stable và danh sách session canary được trả về để drain. Hash ổn định một mình chưa đủ vì nếu mỗi lượt áp dụng lại tỷ lệ hiện tại thì ticket đang mở vẫn có thể đổi cohort.

### B2 — Drift

- PSI main→peak: `0.1438`, mức `watch` (log lưu tại `submission/evidence/b2-drift.txt`).
- `giao_tre`: `45.0% → 57.5%`; `hang_hong`: `15.0% → 5.0%`; `sai_dia_chi`: `20.0% → 17.5%`; `hoan_tien`: `10.0% → 10.0%`; `khac`: `10.0% → 10.0%`.
- Bundle không đổi nhưng phân phối đầu vào đổi nên metric production có thể đổi. Eval v2 trên peak (`submission/reports/eval-v2-f6f7ba01.json`, run `eval-peak-583f8323`, dataset `ds-016dec010c`): score `83.3%`, category `90.0%`, priority `65.0%`, escalate `95.0%`, p95 `1100.8 ms`.
- Đề xuất cảnh báo: `<0.1` stable, `0.1–0.2` watch và `>0.2` drift; chỉ hành động khi PSI vượt ngưỡng cùng lúc với metric chất lượng giảm để tránh false positive.

## 8. Kiểm thử và tình trạng hoàn thiện

- `pytest -q`: **11 passed in 0.08s**.
- `python src/run.py status`: production là v2; audit có `paused`, `promoted`, `blocked`, `override-promoted`, `rolled-back`.
- Code CP1–CP5 và bonus đã hoàn thiện; đã bổ sung đủ log CP3 (`cp3-gate-inconclusive.txt`, `cp3-gate-v1-temp.txt`) và log B2 (`b2-drift.txt`). Các bằng chứng còn phụ thuộc thao tác GitHub/Langfuse bên ngoài workspace là ảnh PR check xanh/đỏ, link PR và ảnh chụp Langfuse cho CP2/CP4/CP5 (nếu cần bổ sung thêm ngoài trace id).

## 9. Khó khăn và cách xử lý

- Gemini từng trả `503` và môi trường cảnh báo thiếu `opentelemetry.util.genai`; CP2–CP5 vẫn chạy offline theo thiết kế.
- Test mặc định gặp lỗi permission ở thư mục tạm `E:\tmp`; đã xác nhận lại với `--basetemp` trong workspace và toàn bộ 11 test pass.

## 10. Tự đánh giá

Phần triển khai, report JSON, registry, audit, test bonus và report cá nhân đã hoàn thiện theo dữ liệu của MSSV `2A202604033`. Hai mục cần thao tác ngoài repo trước khi nộp là chụp/bổ sung ảnh GitHub Actions cho PR v2 (xanh), v3-hotfix (đỏ), và xác nhận các link trace Langfuse ở chế độ coach có thể mở được.

## 11. Tài liệu tham khảo

- README.md, CHECKPOINTS.md, RUBRIC.md và RULES.md của lab.
- Langfuse Cookbook: Observability for Google ADK.
- Công cụ AI đã dùng: ChatGPT/Codex để đọc hướng dẫn, kiểm tra code, phân tích test và hoàn thiện diễn giải; số liệu/report/trace là của MSSV này.
