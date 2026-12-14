# Bài làm Ngày 27 · FinOps

Họ tên: Chu Quang Linh
Mã sinh viên: 2A202603809

> Thông tin sinh viên lấy theo tên thư mục bài nộp. Số liệu dưới đây được chạy offline trên dữ liệu và bảng giá của đề, không phải báo giá hiện hành của nhà cung cấp.
>
> Tái tạo toàn bộ bằng `python exercises/run_submission.py` từ thư mục gốc. Kiểm tra độc lập: `cd exercises` rồi `python -m pytest -q -p no:cacheprovider` (55/55 test pass). Các ứng viên gate bị FAIL là kết quả đúng của bài tập.

## Bài 1 · Unit economics

1. Với 3.000 input + 400 output, A tốn **$0,0100/call**, B **$0,0005/call**: B rẻ hơn **20 lần**. Nhưng A tốn **$15,20 / 92 = $0,165217/resolved ticket**, B **$45,40 / 70 = $0,648571/resolved ticket**: B đắt hơn **3,9256 lần**. B có 4 call/ticket, chỉ giải quyết 70%, nên 30 lần escalation sang người tốn **$45**, chiếm **99,12%** tổng cost; model chỉ $0,20 và tool $0,20. Request RAG của đề là $0,0214. Xem [ledger từng ticket](cost_ledger.csv), [tổng hợp](cost_summary.csv) và [output](results/cost_calculator.txt).

2. Gọi chi phí mỗi lần chuyển sang người là **h USD**. Với cùng kịch bản 100 ticket, `CPR_A = (3,2 + 8h)/92`, `CPR_B = (0,4 + 30h)/70`. Giải `70(3,2 + 8h) = 92(0,4 + 30h)` được **h = 187,2/2.200 = $0,0850909/ticket escalation**; khi đó hai cấu hình đều khoảng **$0,042182/resolved ticket**. Dưới mức này B rẻ hơn; trên mức này A rẻ hơn. Đây là phân tích độ nhạy, giả định số call và tỉ lệ resolved không đổi theo h.

3. Requests served đếm cả retry, loop và câu trả lời sai như thành công, còn cost/token không phản ánh số token, tool hay chuyển sang người. Cắt giá mỗi call có thể làm nhiều lần gọi hơn và ít ticket được giải quyết hơn. Cần đo tổng chi phí mọi ticket chia số ticket agent giải quyết đúng, đồng thời theo dõi chất lượng, latency và tải nhân sự để tránh tối ưu sai mục tiêu.

## Bài 2 · Visibility & attribution

1. Trong **mẫu log prod được cung cấp**, tổng spend chính xác **$0,32375**: acme **$0,132 (40,8%)**, lawfirm **$0,116 (35,8%)**, startup_x **$0,04875 (15,1%)**, chưa xác định tenant **$0,027 (8,3%)**. Vì vậy acme đứng đầu phần đã quy được tenant; chưa thể kết luận tuyệt đối tenant cao nhất: nếu $0,027 thuộc lawfirm thì lawfirm sẽ thành $0,143 và vượt acme. Không suy rộng 12 dòng log thành toàn bộ chi phí tháng. Nhóm thiếu tenant 8,3% khác với **spend thiếu ít nhất một tag bắt buộc = $0,01875/$0,32375 = 5,79%** (req-007 thiếu user, req-008 thiếu feature). req-012 thiếu tenant nhưng vẫn đủ ba tag bắt buộc; req-010 lấy tenant từ team_id. Xem [showback](showback.md); bảng hiển thị làm tròn 4 chữ số, phép tính dùng giá trị gốc.

2. Gateway chuẩn hóa và kiểm tra **sau khi bổ sung metadata tin cậy, trước khi gọi provider**: user_id từ danh tính xác thực; feature từ route/registry của ứng dụng; model là model thực sự được router chọn cho từng call. Với batch/service/anonymous hợp lệ, dùng service principal hoặc session ID có namespace riêng và có thể truy vết, không bịa user ID. Thiếu thông tin sau bước bổ sung thì trả lỗi rõ ràng và chưa phát sinh provider spend. Kiểm tra giá trị không rỗng, định dạng và quyền gắn tenant; truyền metadata qua cả retry/escalation. Kiểm soát thêm tenant/env để giảm phần chưa phân bổ, dù hai trường này ngoài bộ ba tối thiểu. Theo dõi untagged_share và đối soát invoice để kiểm chứng về 0.

3. Bắt đầu bằng **showback**, vì còn thiếu attribution và dữ liệu mới là mẫu. Tenant xem chi phí, sửa tag và đối soát trước khi chuyển thành chargeback. Rủi ro: chỉ hiển thị mà không phân bổ tiền có thể thiếu động lực giảm lãng phí; xử lý bằng ngân sách, cảnh báo và người chịu trách nhiệm từng tenant. Chỉ chargeback khi attribution, phân bổ shared cost và quy trình xử lý tranh chấp đủ ổn định.

## Bài 3 · Routing & cascade theo Pareto

1. Trên 1.000 ticket, seed 42, quét ngưỡng **0,0–1,0 bước 0,1**, human cost = 0, gate 90% chọn **0,6**: resolved **905/1.000 = 90,5%**, escalate lên Sonnet **174/1.000 = 17,4%**, tổng **$1,8048437**, **$0,001994302/resolved**. Baseline Sonnet giải quyết **98,3%**, tổng **$8,046994**, **$0,008186159/resolved**. Tiết kiệm `1 − 0,001994302/0,008186159` = **75,64%**. Đây là ngưỡng tốt nhất trong lưới đã quét, không khẳng định tối ưu trên mọi ngưỡng liên tục. Xem [pareto.csv](pareto.csv) và [output](results/cascade.txt). Gate 90% này chỉ xét resolution; không đồng nghĩa đã qua gate đa tiêu chí ở bài 7.

2. Khi **human_cost_usd = 1,5**, ngưỡng tốt nhất trong các cascade chuyển thành **1,0**, resolution 98,3%, tổng **$33,9493437**, **$0,034536464/resolved**. Baseline cùng human cost chỉ **$33,546994 / 983 = $0,034127156/resolved**, nên cascade tốt nhất vẫn **đắt hơn 1,20%**; nếu được chọn cả baseline, giữ Sonnet trực tiếp. Ngưỡng 0,6 có 95 ticket chưa giải quyết, thêm $142,50, khiến CPR lên **$0,159452866**. Chi phí chuyển sang người lớn hơn nhiều cost token nên ưu tiên giảm thất bại. Xem [quét có human cost](pareto_human_1_5.csv) và [so sánh hai kịch bản](results/cascade_sensitivity.json).

3. Với human cost = 0, **chỉ ngưỡng 1,0 trong lưới** đắt hơn baseline: **$0,008595467** so với **$0,008186159/resolved**, tăng **5%**. Mọi confidence đều dưới 1,0 nên cả 1.000 ticket trả cả Haiku lẫn Sonnet; chất lượng cuối giống Sonnet nhưng thêm **$0,4023497** tiền Haiku. Với human cost = $1,50, **cả 11 ngưỡng** đều đắt hơn baseline tương ứng: ngưỡng thấp làm nhiều ticket phải chuyển sang người, ngưỡng cao chịu thêm lần gọi Haiku trước Sonnet.

4. Cần eval thực có nhãn, tách tập chọn ngưỡng và tập kiểm định; phân tầng tenant, ngôn ngữ, độ khó, tác vụ rủi ro và theo thời gian. Kiểm tra calibration confidence, lỗi tự tin cao, độ bất định của resolution và drift; đo tool cost, retry, human cost và toàn bộ token thật. Đo p95 latency/TTFT cả nhánh escalate, tải cao, giới hạn provider và cache lạnh. Đưa qua gate đa tiêu chí rồi canary, theo dõi lỗi/chi phí và có rollback. Lưu ý baseline bài 3 sinh ra **98,3%** trong khi fixture baseline bài 7 là **92%**; đó là hai bộ số liệu của đề, không thay thế lẫn nhau.

## Bài 4 · Prompt caching

1. Với Sonnet, giải `h×0,05 + (1−h)×w = 1`: TTL 5 phút **h = 0,25/1,20 = 20,83%**; TTL 1 giờ **h = 1/1,95 = 51,28%**. Cache có lời khi hit rate cao hơn điểm hòa vốn tương ứng. Chọn 1 giờ nếu prefix còn hợp lệ và có lượt dùng lại sau 5 phút, làm hit rate tăng đủ bù write premium. Cụ thể so sánh `2−1,95h_1h < 1,25−1,20h_5m`. Nếu TTL 5 phút đã hit 80%, TTL 1 giờ phải **hit trên 87,69%** mới rẻ hơn. Cần đo phân bố thời gian tái sử dụng và invalidation thực tế; không chỉ so hai ngưỡng hòa vốn.

2. Cache so khớp toàn bộ prefix đến breakpoint. Order ID thay đổi ở đầu làm prefix khác ngay từ segment đầu, dù system/policy/tools phía sau giống nhau; mỗi key mới là miss và phải trả giá ghi cache. Mẫu của đề: ổn định trước **9 hit/1 miss (90%)**, order trước **2 hit/8 miss (20%)**; hai hit do A1 và B2 lặp lại, nên **không phải 0% trên mẫu này**. Nếu mọi order ID đều mới thì layout order trước có 0 hit. Shared prefix giữa A1 và B2 là **8.000 token** với layout tốt, **0 token** với layout xấu. Mô phỏng này bỏ qua TTL, dung lượng và eviction.

3. Hit 80% với TTL 5 phút: prefix kỳ vọng **$0,00464**, suffix **$0,00040**, output **$0,00500**, tổng **$0,01004**; output chiếm **49,80%**. Không cache **$0,0214/request → $64.200/tháng**; cache **$30.120/tháng** ở 100.000 request/ngày × 30 ngày, tiết kiệm **$34.080 (53,08%)**. Đòn bẩy tiếp theo là giảm output thừa bằng câu trả lời súc tích, giới hạn phù hợp từng tác vụ và routing model qua eval gate; vẫn đo khả năng giải quyết ticket để tránh giảm chất lượng. Xem [output](results/caching.txt).

4. **Tùy chọn llama.cpp:** chưa chạy vì môi trường bài nộp không có server/model llama.cpp được cấu hình; không dùng mô phỏng làm số đo TTFT thật. Kết quả offline về prefix ở câu 2 là bằng chứng đã chạy. Khi có môi trường: cố định model, tokenization, phần cứng và concurrency; xác minh server bật cơ chế tái sử dụng prefix/KV cache và định nghĩa metric hit; chạy hai layout với cùng chuỗi order ID, cache lạnh riêng từng lượt, nhiều lần lặp; báo hit rate, median/p95 TTFT và số token prefix tái dùng. Dự kiến layout ổn định có hit cao hơn và TTFT thấp hơn, cần đo để xác nhận.

## Bài 5 · Semantic-cache trap

1. Với character trigram offline, **ngưỡng 0,85** có **8 hit/16 cặp**, gồm **1 true hit và 7 false hit**: false-hit rate **7/8 = 87,5%** (mẫu số là số hit, không phải 16 cặp hay 8 near-miss). Ví dụ hai mã đơn gần giống có thể dùng nhầm thông tin giao hàng/hoàn tiền, khiến khách nhận câu trả lời sai và có thể lộ thông tin đơn khác. Thêm entity guard còn **1 true hit, 0 false hit**, hit rate **6,25%**; đây chỉ là kết quả trên tập nhỏ của đề. Xem [toàn bộ điểm similarity và bảng quét](results/trap.txt).

2. Tăng lên **0,95** cho **0 hit, 0 false hit**: false-hit rate được quy ước 0 khi không có hit, không chứng minh cache hữu ích hay an toàn ngoài mẫu. Nó cũng bỏ mất toàn bộ 8 paraphrase có cùng đáp án, làm mất lợi ích cache. Ở 0,80 có 11 hit/8 false; 0,90 vẫn 7 hit/6 false. Similarity đo độ gần câu, không bảo đảm câu trả lời tái sử dụng được; cần guard ngữ nghĩa/metadata và eval precision cùng recall, không chỉ đẩy ngưỡng.

3. Guard hiện chỉ so tập từ chứa chữ số đã viết hoa, bỏ # đầu. Nó không phân biệt phủ định **có/không**, ngày tháng viết bằng chữ, tên người/địa chỉ không có số, thay đổi ý định; cùng entity vẫn có thể hỏi hai thuộc tính khác nhau. Dùng tập cũng mất vai trò/thứ tự entity. Cùng câu và entity nhưng khác tenant, quyền truy cập hoặc dữ liệu đã đổi theo thời gian vẫn có thể sai. Cần namespace tenant/quyền, loại tác vụ phù hợp, freshness/TTL và invalidation theo nguồn dữ liệu; tác vụ nhạy cảm hoặc không chắc thì miss, gọi nguồn thật.

4. **Embedding thật (tùy chọn):** chưa đo vì bài chạy offline, không có API key được cung cấp. Không thể kết luận chỉ từ việc paraphrase có điểm cao hơn: điều đó có thể tăng true hit, nhưng near-miss chỉ khác mã cũng có thể cao điểm nên rủi ro vẫn tồn tại hoặc tăng. Cần đo trên cùng tập nhãn với embedding/version cụ thể, quét 0,80/0,85/0,90/0,95, ghi hit/true hit/false hit và so guard bật/tắt; rồi kiểm định trên tập lớn độc lập. Không dùng số liệu trigram để suy ra số liệu embedding thật.

## Bài 6 · Log sampling

1. Với **5.000 trace, seed 7**, từ **50.000 log giữ 8.538**, giảm **5,856 lần**, loại **82,924%**. Giữ đủ **98/98 ERROR**. Có **567/5.000 = 11,34% trace** thuộc nhóm bắt buộc giữ, tương ứng 5.670 log, trước cả sampling các trace thường; vì vậy mức giảm tối đa trên mẫu đã dưới 8,82 lần. INFO thường được giữ 10% còn DEBUG 1%, nên mức 10–100× không áp cho toàn bộ hỗn hợp có lỗi/chậm/đắt. 1 triệu log/ngày × 4 KB với đơn giá bài tập: ingest **$0,40** + index **$1,70** = **$2,10/ngày**, sau sampling khoảng **$0,358596/ngày** (in ra $0,36). Xem [output](results/sampler.txt).

2. Hash trace_id cho quyết định ổn định qua các log, lần chạy và các service cùng policy, giúp giữ ngữ cảnh của trace và replay quyết định sampling; tung đồng xu từng log dễ chỉ giữ những mảnh rời. Cụ thể policy này giữ toàn bộ trace bắt buộc; với trace thường bucket < 0,01 giữ cả INFO/DEBUG, từ 0,01 đến dưới 0,10 chỉ giữ INFO, ngoài 0,10 bỏ cả hai. Vì hai level có rate khác nhau, **không phải mọi trace thường đều được giữ/bỏ toàn bộ**; cùng level trong trace mới đồng nhất.

3. Head sampling quyết định khi request bắt đầu, chưa biết latency cuối, cost tích lũy hay ERROR/WARN ở bước sau; có thể bỏ mất loop dài, retry, cold start và hóa đơn bất thường cần điều tra. Tail sampling gom theo trace_id rồi quyết định sau khi kết thúc/timeout, bảo đảm giữ đủ ngữ cảnh theo policy. Cần buffer có giới hạn và xử lý trace timeout/thiếu span, vì chờ vô hạn cũng tốn tài nguyên.

4. Giữ các luật bắt buộc; duy trì cohort bình thường theo hash, phân tầng tenant/feature và lấy quota đại diện để tránh nhóm volume thấp mất dấu. Có thể tăng DEBUG tạm thời cho một cohort nhỏ trong khoảng thời gian xác định, giảm payload/ẩn dữ liệu nhạy cảm, rút retention hoặc chỉ index log cần tìm kiếm, lưu phần còn lại ở storage rẻ. Theo dõi events/bytes và dự toán `log_cost` trước khi đổi rate; tự hết hạn đợt debug. Dùng metrics/counter không sampling cho tổng request, tổng spend và error rate, hoặc trọng số theo xác suất giữ cho phần log thường; không lấy tỉ lệ lỗi trực tiếp từ log đã ưu tiên giữ lỗi.

## Bài 7 · Cut-validation gate

1. **100% Haiku** rẻ nhất: **$0,00049/resolved**, giảm **94,02%** so với $0,00819. Nhưng eval **0,818 < 0,90**, và giảm **0,102 > 0,02** so baseline 0,92; bị loại với `eval_below_min`, `eval_regression`. Trong 4 fixture, chỉ cascade 0,6 qua đủ gate. Bảng dưới dùng percentile nearest-rank, n = 20 nên p95 là phần tử thứ 19; cost gồm đúng dữ liệu fixture của bài 7.

   | Ứng viên | Eval | p95 latency (ms) | p95 TTFT (ms) | USD/resolved | Tiết kiệm | Kết quả / exit |
   |---|---:|---:|---:|---:|---:|---|
   | Cascade 0,6 | 0,905 | 3.900 | 700 | 0,00199 | 75,70% | PASS / 0 |
   | Haiku only | 0,818 | 1.900 | 300 | 0,00049 | 94,02% | FAIL chất lượng / 1 |
   | Scale-to-zero | 0,920 | 9.400 | 8.900 | 0,00680 | 16,97% | FAIL latency và TTFT / 1 |
   | Order ID trước | 0,920 | 3.350 | 560 | 0,00910 | −11,11% | FAIL không tiết kiệm / 1 |

   SLO: eval ≥ 0,90; giảm eval ≤ 0,02; p95 latency ≤ 4.000 ms; p95 TTFT ≤ 800 ms; cost phải giảm nghiêm ngặt. Xem [stdout và exit code cả 4 lần chạy](gate_results.txt), [bảng máy đọc](gate_results.csv). 75,70% ở fixture gate khác 75,64% ở bài 3 do số liệu fixture đã làm tròn và độc lập.

2. Giữ warm pool nhỏ/minimum một replica, nạp sẵn model; scale phần công suất còn lại theo tải hoặc prewarm trước giờ có traffic. Khi cold start chưa xong có thể route sang provider đang sẵn sàng. Cách này có thể giữ phần lớn lợi ích giảm replica ban đêm nhưng phải **đo lại** chi phí và p95 trên tải thực/cold start; không tự coi bản sửa đã PASS. Fixture hiện p95 TTFT **8.900 > 800 ms**, latency **9.400 > 4.000 ms**, nên cần sửa cả hai, không chỉ TTFT.

3. Đây là gate phê duyệt **cắt cost**, nên chất lượng/SLO đạt mà cost bằng hoặc cao hơn baseline không hoàn thành mục tiêu. Order ID trước làm cache miss và trả write premium: CPR **$0,00910 > $0,00819**, tăng **11,11%**. Điều kiện `>=` cũng loại trường hợp bằng giá. Nếu thay đổi có mục tiêu sản phẩm khác thì cần tiêu chí phê duyệt riêng; không gọi đó là tiết kiệm đã được gate xác nhận.

4. Đặt script vào CI trên cùng tập eval/bộ đo với baseline đã version hóa, trước merge hoặc cập nhật router, prompt/cache layout, model hay autoscaling. Exit 1 chặn triển khai; exit 0 mới được canary và theo dõi sau triển khai để rollback khi chất lượng/latency/cost xấu đi. Lưu baseline, candidate, SLO, phiên bản dataset/model, báo cáo và người duyệt để audit. Override phải là ngoại lệ có thời hạn, nêu rõ lý do, rủi ro và rollback, có chủ dịch vụ/SRE cùng người phụ trách chất lượng nghiệp vụ phê duyệt; không cho tác giả thay đổi tự bỏ gate hoặc sửa SLO để hợp thức hóa FAIL.
