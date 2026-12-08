# CLAUDE.md: kiemthu-truyXuatNongSan

Dự án kiểm thử (bài tập nhóm môn Kiểm thử) cho app mobile của codebase truyXuatNongSan. **Đọc `HANDOFF.md` trước khi làm bất cứ việc gì**: nó giữ mục tiêu, các quyết định đã chốt và bước tiếp theo.

- Quy trình: skill `qa-jira-zephyr` (`/Users/macos/.claude/skills/qa-jira-zephyr/`). Dựng và lái app: skill `.claude/skills/verify-agritrace/`.
- Mã nguồn được kiểm (SUT) ở `/Users/macos/Downloads/truyXuatNongsan`, **chỉ đọc**: không sửa, không commit, không push vào đó. Quy ước của đội phát triển trong SUT (CLAUDE.md, AGENTS.md) không áp dụng cho repo này.
- Viết tài liệu, test case, bug, commit bằng tiếng Việt.
- Không bịa kết quả hay bug: chỉ ghi Pass/Fail đã chạy thật, có bằng chứng; ca không chạy được thì Not Executed kèm lý do.
- Token đọc từ `~/zephyr_token.txt`, `~/jira_token.txt`; không in, không ghi vào repo. `automation/config.json` không chứa bí mật.
- Ưu tiên công cụ sinh ra sản phẩm (script sinh CSV, flow, dashboard) hơn làm tay, để người chấm chạy lại được.
- Cập nhật `HANDOFF.md` khi xong mỗi bước hoặc khi chốt quyết định mới.
