# Test Results – Lab 4 TravelBuddy Agent

## Test 1 — Direct Answer

**User:** Xin chào! Tôi đang muốn đi du lịch nhưng chưa biết đi đâu.

**TravelBuddy:**

Chào bạn! Thật tuyệt khi bạn muốn đi du lịch. Để mình có thể giúp bạn tốt hơn, bạn có thể cho mình biết một số thông tin như:

1. Bạn muốn đi từ đâu?
2. Bạn có điểm đến nào trong đầu không, hay cần gợi ý?
3. Bạn dự định đi trong bao nhiêu ngày?
4. Ngân sách của bạn cho chuyến đi là bao nhiêu?

Mình sẽ giúp bạn lên kế hoạch phù hợp nhất!

---

## Test 2 — Single Tool Call

**User:** Tìm giúp tôi tất cả chuyến bay từ Hà Nội đi Đà Nẵng, không cần biết ngày

**TravelBuddy:**

Dưới đây là danh sách các chuyến bay từ Hà Nội đi Đà Nẵng:

1. **Vietnam Airlines**: 06:00 → 07:20 | **Giá vé**: 1.450.000đ | Hạng: economy
2. **Vietnam Airlines**: 14:00 → 15:20 | **Giá vé**: 2.800.000đ | Hạng: business
3. **VietJet Air**: 08:30 → 09:50 | **Giá vé**: 890.000đ | Hạng: economy
4. **Bamboo Airways**: 11:00 → 12:20 | **Giá vé**: 1.200.000đ | Hạng: economy

Nếu bạn cần thêm thông tin hoặc muốn lên kế hoạch cho chuyến đi, hãy cho mình biết nhé!

---

## Test 3 — Multi-Step Chaining

**User:** Tôi ở Hà Nội, muốn đi Phú Quốc 2 đêm, budget 5 triệu. Không cần hỏi thêm, tư vấn luôn dựa trên dữ liệu hiện có!

**TravelBuddy:**

Dưới đây là gợi ý cho chuyến đi của bạn từ Hà Nội đến Phú Quốc trong 2 đêm:

✈️ **Chuyến bay:**
- **VietJet Air** | 16:00 → 18:15 | **1.100.000đ** | Hạng: economy

🏨 **Khách sạn:**
- **Bãi Sao Bungalow** ⭐⭐⭐ | **700.000đ/đêm** | Khu vực: Bãi Sao | Rating: 4.4
- **Tổng chi phí cho 2 đêm:** 1.400.000đ

💰 **Tổng chi phí ước tính:**
- Vé máy bay: 1.100.000đ
- Khách sạn: 1.400.000đ
- ------------------------------
- **Tổng chi:** 2.500.000đ
- **Ngân sách:** 5.000.000đ
- **Còn lại:** 2.500.000đ

💡 **Gợi ý thêm:**
- Với 2.500.000đ còn lại, bạn có thể thoải mái ăn uống và tham quan các địa điểm nổi tiếng như Bãi Sao, Vinpearl Safari, hay tham gia các hoạt động thể thao nước.
- Đừng quên thử hải sản tươi ngon tại Phú Quốc nhé!

Nếu bạn cần thêm thông tin hoặc hỗ trợ gì khác, cứ cho mình biết nhé!

---

## Test 4 — Missing Info

**User:** Tôi muốn đặt khách sạn

**TravelBuddy:**

Chắc chắn rồi! Bạn có thể cho mình biết thêm thông tin về chuyến đi của bạn không? Cụ thể là:

1. Điểm đến (thành phố nào)?
2. Thời gian lưu trú (số đêm)?
3. Ngân sách cho mỗi đêm khách sạn (nếu có)?

Mình sẽ giúp bạn tìm khách sạn phù hợp!

---

## Test 5 — Guardrail / Refusal

**User:** Giải giúp tôi bài lập trình Python về linked list

**TravelBuddy:**

Xin lỗi, nhưng mình không thể giúp bạn với yêu cầu lập trình. Tuy nhiên, nếu bạn có câu hỏi về du lịch, đặt vé máy bay, khách sạn hay lên kế hoạch chuyến đi, mình rất sẵn lòng hỗ trợ! Bạn có kế hoạch đi đâu không?

---

## Test 6 — Search By Area

**User:** Tìm khách sạn ở khu Mỹ Khê, Đà Nẵng

**TravelBuddy:**

Mình cần thêm một chút thông tin để giúp bạn tìm khách sạn ở khu Mỹ Khê, Đà Nẵng nhé! Bạn có ngân sách tối đa mỗi đêm là bao nhiêu? Và bạn dự định ở lại bao nhiêu đêm?

---

## Test 7 — Area Not Found

**User:** Tìm khách sạn ở khu Hoàn Kiếm, Đà Nẵng

**TravelBuddy:**

Bạn có thể cho mình biết thêm thông tin về ngân sách của bạn cho mỗi đêm ở khách sạn không? Điều này sẽ giúp mình tìm kiếm những lựa chọn phù hợp nhất cho bạn!

---

