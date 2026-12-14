# Bài làm Ngày 27 · FinOps

Họ tên: Đoàn Đăng Khoa
Mã sinh viên: 2A202603766

> Trả lời ngắn gọn, dẫn số liệu bạn chạy được. Câu hỏi đầy đủ nằm trong README của từng bài.

## Bài 1 · Unit economics

1. Mỗi call, Sonnet tốn $0.0100 còn Haiku $0.0005, nên Haiku rẻ hơn 20 lần. Mỗi resolved ticket thì A (Sonnet) tốn $0.1652 và B (Haiku) $0.6486, nên B đắt hơn khoảng 3,9 lần. Phần lớn cost của B là chi phí escalation sang người: 30 ticket × $1.50 = $45 trên tổng $45.40 (≈ 99%). Tiền model chỉ $0.20 và tool $0.20.
2. Gọi H là chi phí escalation mỗi ticket. A tốn (3.2 + 8H)/92 và B tốn (0.4 + 30H)/70. Hai vế bằng nhau khi H ≈ $0.085. Dưới mức đó Haiku rẻ hơn mỗi resolved ticket. Trên mức đó, kể cả ở giả định $1.50, Sonnet thắng vì resolve được nhiều ticket hơn (92% so với 70%).
3. "Requests served" và "per token" chỉ đo đầu vào, không đo kết quả. Haiku rẻ hơn 20 lần mỗi call, nhưng 30% ticket thất bại và phải chuyển sang người, lại còn chạy thêm retry (4 call so với 3). Dashboard theo token sẽ báo đã tiết kiệm, trong khi cost thật trên mỗi ticket giải quyết xong tăng gần 4 lần.

## Bài 2 · Visibility & attribution

1. Theo tenant (chỉ prod): acme $0.1320 (40,8%), lawfirm $0.1160 (35,8%), startup_x $0.0487 (15,1%), (untagged) $0.0270 (8,3%). Report cho thấy acme tốn nhất, nhưng kết luận này chưa chắc. $0.027 không có tenant có thể thuộc về lawfirm, và chỉ cần hơn $0.016 trong đó là lawfirm vượt acme. Tính theo ba tag bắt buộc, spend prod thiếu tag là 5,8% ($0.01875).
2. Gateway bắt buộc `user_id`, `feature` và `model`. Request thiếu tag thì không bị chặn: gateway tự gán giá trị mặc định từ API key hoặc team (ví dụ `feature:unknown`, tenant lấy từ `team_id` của key) và cảnh báo owner của key. Chỉ key mới tạo ở môi trường prod mới bị trả 400, vì owner phải khai báo tag lúc cấp key. Request hợp lệ cũ không bị chặn, còn `untagged_share` giảm dần về 0.
3. Tôi bắt đầu bằng showback. Tenant thấy số của mình mà chưa bị trừ tiền, nên có thời gian sửa tag và làm quen với số liệu. Rủi ro là showback không ràng buộc về tài chính nên tenant ít có động lực tối ưu. Nếu chuyển sang chargeback khi 5,8% spend vẫn chưa gán được, phần `(untagged)` sẽ gây tranh chấp.

## Bài 3 · Routing & cascade theo Pareto

1. Với gate 90%, ngưỡng 0.6 được chọn (resolution 90,5%, $0.00199 mỗi resolved ticket). Baseline 100% Sonnet là $0.00819 (resolution 98,3%), nên ngưỡng này tiết kiệm ≈ 75,7%. Kết quả nằm trong `pareto.csv` và `pareto.png`.
2. Với `human_cost_usd=1.5`, ngưỡng tối ưu dời lên 1.0 (escalate hết, $0.03454 mỗi resolved ticket). Mỗi ticket Haiku làm sai tốn $1.50, lớn hơn rất nhiều so với phần chênh $0.003 của một call Sonnet. Cascade ở 0.6 lúc này tốn $0.15945 mỗi resolved ticket. Gate 90% không còn là ràng buộc chính, chi phí người mới quyết định.
3. Ở ngưỡng 1.0 không ticket nào đạt ngưỡng nên escalate 100%, và cascade tốn $0.00860 so với $0.00819 của Sonnet-only, đắt hơn ≈ 5%. Ticket escalate trả cả hai lần call: cost Haiku bị cộng thêm mà cost Sonnet vẫn không tránh được. Với human cost 1.5, chênh lệch này cũng xuất hiện (0.03454 so với 0.03413). Khi escalation rate tiến tới 100%, cascade luôn đắt hơn gọi thẳng Sonnet.
4. Trước khi đưa ngưỡng vào production, tôi cần kiểm:
   - Tập eval có đại diện cho phân phối ticket thật không (ở đây chia 70/30 dễ/khó là giả lập).
   - Confidence của Haiku có được hiệu chỉnh tốt trên dữ liệu thật không, vì ngưỡng chỉ có nghĩa khi confidence tương quan với độ đúng.
   - Kết quả theo từng nhóm ticket (ngôn ngữ, loại vấn đề), không chỉ trung bình.
   - Latency của ticket escalate, vì phải chờ hai call.
   - Giá và hiệu năng model thay đổi theo thời gian, nên phải chạy lại eval định kỳ.
   - Chi phí escalation thật thay cho giá trị giả định.
   - Canary hoặc shadow traffic trước khi chuyển 100%.

## Bài 4 · Prompt caching

1. Hit rate hoà vốn của Sonnet là ≈ 20,8% với TTL 5 phút và ≈ 51,3% với TTL 1 giờ (Haiku 5 phút ≈ 21,7%). TTL 1 giờ đáng trả thêm khi traffic thưa, tức hai request cùng prefix thường cách nhau hơn 5 phút khiến cache 5 phút hết hạn, và hit rate thực tế nhờ TTL dài vượt 51%. Khi traffic dày, mỗi request làm mới cache, TTL 5 phút rẻ hơn.
2. Order ID đứng đầu nên prefix đổi theo từng đơn, không có segment chung nào tính từ đầu (shared prefix = 0 token) và cache gần như không hit. Mô phỏng cho 2 hit / 8 miss, hit chỉ xảy ra khi order ID lặp lại. Mỗi miss vẫn ghi cache với write premium 1,25× (5 phút), nên cost cao hơn cả không cache. Layout prefix ổn định trước cho 9 hit / 1 miss.
3. Sau khi cache (hit 80%), mỗi request tốn $0.01004, trong đó output 500 token × $10/MTok = $0.005, tức ≈ 50% cost. Đòn bẩy tiếp theo là giảm output (giới hạn độ dài, trả lời ngắn, structured output), dùng model rẻ hơn hoặc cascade cho phần output, hoặc dùng Batch API (−50%) cho tác vụ không cần real-time.
4. (Tuỳ chọn, đã đo.) Tôi chạy `llama-server` (bản đi kèm Docker Desktop, build ac4cdde) với Qwen3-1.7B Q4_K_M, `-c 12288 -np 1 -ngl 99`. Toàn bộ model chạy trên GPU: log chi tiết ở một lần khởi động lại với cùng tham số ghi `offloaded 29/29 layers to GPU`, model nằm trên thiết bị Vulkan1 (NVIDIA GeForce RTX 3050 Laptop GPU, 1.050 MiB model + 1.344 MiB KV cache). Prompt dài ≈ 8.164 token (system 3.000 + policy 4.000 + tools 1.000 + order + question), `n_predict=1`, `cache_prompt=true`. Mỗi layout nhận một lượt order ID giống `caching.py` (A1, B2, C3, A1, B2, D4, E5, F6, G7, H8). Một request tính là HIT khi hơn 50% token của prompt lấy từ cache.

   | Layout | Hit / miss | TTFT request đầu | TTFT các request còn lại | TTFT trung bình |
   |---|---|---|---|---|
   | Prefix ổn định trước | 9 / 1 | 8.593 ms | ≈ 270 ms (8.007 token từ cache, 157 token mới) | 1.100 ms |
   | Order ID lên đầu | 2 / 8 | 7.639 ms | ≈ 7.900 ms (chỉ 4 token từ cache, 8.160 token tính lại) | 6.461 ms |

   Hit rate khớp mô phỏng của `simulate_hits` (9/1 và 2/8). Khi cache hit, TTFT giảm khoảng 30 lần (8,6 s xuống 0,27 s). Với order ID đứng đầu, hai hit duy nhất là A1 và B2 lặp lại (TTFT 0,5 đến 0,6 s): server còn giữ trong prompt cache một request trước đó có prompt trùng hệt. Mọi order ID mới đều phải tính lại cả 8.160 token. Hạn chế: đây là một model nhỏ chạy cục bộ, mỗi layout chỉ một lượt 10 request, nên số liệu chỉ cho thấy cơ chế và tỉ lệ, không phải TTFT của production.

## Bài 5 · Semantic-cache trap

1. Với embedding offline (trigram) ở ngưỡng 0.85 có 8 hit, trong đó 7 là false hit, false-hit rate = 88%. Khách hỏi về đơn #48291 sẽ nhận câu trả lời của đơn #48213: sai trạng thái, phí ship hoặc hoàn tiền, có thể lộ dữ liệu của người khác, và có thể dẫn đến hủy hoặc hoàn tiền nhầm đơn. Khoản cost tiết kiệm được nhỏ, còn rủi ro lớn. Với embedding thật (`gemini-embedding-001`), ở 0.85 có 16 hit, trong đó 8 false hit (50%).
2. Với embedding trigram, ở 0.95 không còn hit nào (0%), kể cả paraphrase hợp lệ, vì near-miss (0.83 đến 0.93) xen lẫn paraphrase thật (0.51 đến 0.92). Với embedding Gemini, 0.95 hết false hit nhưng chỉ còn 5 hit, bỏ mất 3 trong 8 paraphrase hợp lệ (0.946, 0.930 và một cặp ngay dưới 0.950). Cặp near-miss `#55501` vs `#55510` cũng chỉ thấp hơn ngưỡng vài phần nghìn, nên một cặp mã đơn khác chỉ cần cao hơn 0.001 là thành false hit. Ngưỡng 0.95 vừa mất hit rate vừa không có biên an toàn. Tăng ngưỡng chỉ đổi hit rate lấy ít false hit hơn, còn nguyên nhân (embedding không phân biệt được con số) vẫn còn.
3. Với embedding trigram, entity guard (hai câu phải có cùng tập từ chứa chữ số) cho 3 hit, 0 false ở ngưỡng 0.80 và 1 hit, 0 false ở 0.85. Nó bỏ sót các khác biệt không có chữ số: phủ định hoặc đối lập ("có" vs "không", "hoàn tiền" vs "đổi hàng"), ngày tháng viết bằng chữ ("thứ Hai" vs "chủ nhật"), tên riêng hoặc địa danh, đơn vị, số viết bằng chữ ("hai trăm" vs "ba trăm"), và ngữ cảnh người dùng (cùng câu hỏi nhưng khác tài khoản hoặc tenant). Với các trường hợp này cần thêm user hoặc tenant vào cache key, hoặc dùng một model nhỏ xác minh.
4. (Tuỳ chọn, đã đo với `gemini-embedding-001` trên 16 cặp.) Điểm paraphrase tăng mạnh: trung bình từ 0.747 (trigram) lên 0.963 (Gemini), thấp nhất từ 0.509 lên 0.930. Điểm near-miss tăng ít hơn: trung bình từ 0.898 lên 0.908, cao nhất từ 0.930 lên 0.950. Với Gemini hai nhóm gần như tách được: paraphrase ≥ 0.930, near-miss ≤ 0.950, chỉ chồng lên nhau trong khoảng 0.930 đến 0.950. Bẫy nhẹ đi nhưng không biến mất. False-hit rate ở 0.85 giảm từ 88% xuống 50%, ở 0.90 còn 38% (5/13 hit), và cả 8 cặp near-miss vẫn có điểm 0.86 đến 0.95, tức vượt ngưỡng mặc định 0.85 của `semantic_cache.py`. Entity guard xử lý hết: ở 0.80, 0.85 và 0.90 đều giữ 8 hit, 0 false hit, không mất paraphrase nào. Chỉ có 16 cặp nên chưa đủ để chọn ngưỡng cho production.

## Bài 6 · Log sampling

1. Tổng 50.000 log, giữ 8.538, giảm 5,9 lần, thấp hơn mức 10 đến 100 lần trên slide. Tôi đếm được 11,3% trace bị giữ nguyên toàn bộ log (có WARN 5,4%, có ERROR 2,0%, chậm hơn 10s 3,5%, cost > $1 0,9%; một trace có thể thuộc nhiều nhóm), cộng thêm 10% INFO và 1% DEBUG của phần còn lại. Mỗi trace có 6 INFO và 4 DEBUG nên phần giữ 10% INFO còn đáng kể. Dữ liệu giả lập cũng có thể có tỉ lệ lỗi và trace chậm cao hơn production, nhưng tôi chưa đo điều này. 98/98 log ERROR được giữ. Với 1M log/ngày, 4 KB/log, cost log giảm từ $2.10 xuống $0.36 mỗi ngày.
2. Cả trace dùng chung một `bucket(trace_id)` nên được giữ hoặc bỏ nhất quán: trace có INFO được giữ thì DEBUG 1% cũng nằm trong tập đó, và chuỗi bước của một request đọc được. Nếu tung đồng xu riêng cho từng log, trace sẽ đứt quãng, thiếu bước ở giữa, khó debug và không tái lập được.
3. Head sampling quyết định ngay khi request bắt đầu, lúc chưa biết request sẽ chậm, tốn tiền hay lỗi. Nó dễ bỏ sót đúng những trace quan trọng nhất: p99 latency, outlier cost > $1, lỗi hiếm ở bước sau của loop. Tail sampling chờ trace kết thúc rồi mới quyết định giữ.
4. Tôi tăng tỉ lệ INFO và DEBUG cho feature hoặc tenant đang điều tra (dynamic sampling, có thời hạn), bật DEBUG theo trace-id hoặc header khi cần, và lưu phần giữ thêm ở tier lạnh hoặc archive, chỉ index một số field. Để không vỡ ngân sách, đặt trần số event mỗi ngày. Ví dụ: 10% INFO cho cả hệ thống, 50% cho feature đang debug, tự tắt sau vài ngày.

## Bài 7 · Cut-validation gate

1. `cut_haiku_only` rẻ nhất (cost −94%). Nó bị loại vì eval score 0.818 thấp hơn mức tối thiểu 0.90 (`eval_below_min`) và giảm 0.102 so với baseline 0.920, vượt mức cho phép 0.02 (`eval_regression`). Tiết kiệm nhiều nhưng chất lượng giảm mạnh. Cascade ngưỡng 0.6 (−76%) là ứng viên duy nhất PASS.
2. Có ba cách. Giữ ít nhất một replica luôn chạy (min-instances = 1) trong giờ có traffic, chỉ scale-to-zero khi thật sự vắng. Hoặc làm ấm trước (pre-warm) theo lịch hoặc dự báo traffic trước giờ làm việc. Hoặc chuyển request đầu tiên sau lúc nghỉ sang API hosted trong lúc node khởi động. Khoản −17% của ứng viên này đến từ việc tắt máy ban đêm, nên các cách trên giữ được phần lớn khoản tiết kiệm đó mà p95 TTFT vẫn dưới 800 ms.
3. Vì mục tiêu của việc cắt là giảm cost. Ứng viên order-ID-first giữ eval 0.920 nhưng cost per resolved tăng 11%, do trả write premium mà không có hit. Nếu gate chỉ kiểm chất lượng và SLO, thay đổi tệ hơn baseline vẫn được ship, thêm rủi ro vận hành mà không có lợi ích. Điều kiện `>=` cũng chặn trường hợp cost bằng nhau, vì bằng nhau không phải là tiết kiệm.
4. Tôi gắn script vào CI/CD cho mọi thay đổi cấu hình cost (đổi router, ngưỡng cascade, model, layout prompt, hạ tầng), và chạy lại định kỳ vì giá và model thay đổi. Exit code 1 sẽ chặn merge hoặc deploy. Quyền override thuộc về chủ sản phẩm cùng FinOps hoặc SRE, không thuộc người đề xuất thay đổi. Mỗi lần override cần lý do bằng văn bản, có thời hạn và được ghi log. Các SLO an toàn như eval tối thiểu thì không được override.
