// Dựng tiền điều kiện và đọc dữ liệu thử qua API của bản đang chạy (V up). Chỉ dùng cho tiền điều kiện và
// dữ liệu đầu vào (mã tem, liên kết trong thư, mã OTP), không thay cho bước cần chứng minh trên app.
// Gọi: - runScript: {file: ../_chung/api.js, env: {VIEC: <việc>, ...}}; kết quả để ở output.<tên>.
// API mặc định http://localhost:54000/api (cổng đầu tiên verify.mjs chọn); đè bằng `-e API=<url>`.
var GOC = (typeof API !== 'undefined' && API) ? API : 'http://localhost:54000/api';
var XSRF = 'kiemthu-xsrf';
var HTX_B = '00000000-0000-7000-8000-000000000002'; // id cố định trong seed R__seed_dev

function goi(phien, method, path, body) {
  var headers = { 'Cookie': 'XSRF-TOKEN=' + XSRF + (phien ? '; agri_at=' + phien : ''), 'X-XSRF-TOKEN': XSRF };
  var opts = { headers: headers };
  if (method !== 'GET') {
    // http.post của Maestro bắt buộc có thân; lệnh không cần thân (mở lại đơn vị) gửi {}
    headers['Content-Type'] = 'application/json';
    opts.body = JSON.stringify(body === undefined ? {} : body);
  }
  var r = method === 'GET' ? http.get(GOC + path, opts) : http.post(GOC + path, opts);
  if (r.status >= 400) throw new Error(method + ' ' + path + ' → ' + r.status + ': ' + r.body);
  return r;
}

function docJson(r) {
  return r.body ? JSON.parse(r.body) : null;
}

/** Phiên tiền điều kiện qua /dev/login (công cụ dev), trả cookie agri_at. */
function dangNhap(email) {
  var r = goi(null, 'POST', '/dev/login', { email: email });
  var m = /agri_at=([^;,\s]+)/.exec(JSON.stringify(r.headers));
  if (!m) throw new Error('/dev/login ' + email + ' không trả cookie agri_at');
  return m[1];
}

function cho(ms) {
  var den = Date.now() + ms;
  while (Date.now() < den) { /* Maestro JS không có setTimeout */ }
}

/** Tin mới nhất trong hộp thư giả lập gửi tới `nguoiNhan`, tạo sau `tu` (ms), khớp `mau`; đợi tối đa 60 giây. */
function tinMoi(nguoiNhan, tu, mau) {
  var phien = dangNhap('platform@agri.local');
  for (var i = 0; i < 60; i++) {
    var tin = docJson(goi(phien, 'GET', '/dev/inbox?limit=30')) || [];
    tin = tin.items || tin;
    for (var j = 0; j < tin.length; j++) {
      var t = tin[j];
      var den = (t.recipient || '').replace(/\s/g, '');
      if (den.indexOf(nguoiNhan) >= 0 && Date.parse(t.createdAt) >= tu - 2000 && mau.test(t.body || '')) {
        return mau.exec(t.body);
      }
    }
    cho(1000);
  }
  throw new Error('Không thấy tin tới ' + nguoiNhan + ' trong hộp thư giả lập sau 60 giây');
}

function linkApp(duongDan) {
  return 'exp://127.0.0.1:' + METRO + '/--' + duongDan;
}

var viec = VIEC;
var luc = Date.now();
if (viec === 'tam-ngung-htx-b') {
  var p = dangNhap('platform@agri.local');
  var t = docJson(goi(p, 'GET', '/nen-tang/tenants/' + HTX_B)).tenant;
  if (t.status !== 'SUSPENDED') goi(p, 'POST', '/nen-tang/tenants/' + HTX_B + '/suspend', { reason: 'Kiểm thử TC-MB-XT-01-10' });
  output.htxB = docJson(goi(p, 'GET', '/nen-tang/tenants/' + HTX_B)).tenant.status;
} else if (viec === 'mo-lai-htx-b') {
  var p2 = dangNhap('platform@agri.local');
  var t2 = docJson(goi(p2, 'GET', '/nen-tang/tenants/' + HTX_B)).tenant;
  if (t2.status === 'SUSPENDED') goi(p2, 'POST', '/nen-tang/tenants/' + HTX_B + '/reopen');
  output.htxB = docJson(goi(p2, 'GET', '/nen-tang/tenants/' + HTX_B)).tenant.status;
} else if (viec === 'dat-lai') {
  // Yêu cầu đặt lại mật khẩu cho EMAIL rồi lấy liên kết trong thư
  goi(null, 'POST', '/auth/password/forgot', { email: EMAIL });
  var m = tinMoi(EMAIL, luc, /(https?:\/\/\S+\/dat-lai-mat-khau\?token=([A-Za-z0-9_\-.~%]+))/);
  output.lienKet = m[1];
  output.token = decodeURIComponent(m[2]);
  output.link = linkApp('/dat-lai-mat-khau?token=' + m[2]);
} else if (viec === 'dat-mat-khau') {
  // Dùng liên kết TOKEN đặt mật khẩu MAT_KHAU (tiền điều kiện "vừa đặt lại mật khẩu")
  goi(null, 'POST', '/auth/password/reset', { token: TOKEN, newPassword: MAT_KHAU, confirmPassword: MAT_KHAU });
  output.daDat = true;
} else if (viec === 'moi') {
  // admin@htx-demo.local mời EMAIL (vai trò VAI_TRO), lấy liên kết kích hoạt trong thư mời. Chạy lại khi EMAIL
  // đã được mời (chưa kích hoạt) thì gửi lại lời mời thay vì mời mới (mời trùng email bị từ chối).
  var a = dangNhap('admin@htx-demo.local');
  var daMoi = (docJson(goi(a, 'GET', '/iam/users')) || []).filter(function (u) { return u.email === EMAIL; })[0];
  if (daMoi) goi(a, 'POST', '/iam/users/' + daMoi.id + '/resend-invitation');
  else goi(a, 'POST', '/iam/users', { email: EMAIL, fullName: TEN, roleKey: VAI_TRO });
  var k = tinMoi(EMAIL, luc, /(https?:\/\/\S+\/kich-hoat\?token=([A-Za-z0-9_\-.~%]+))/);
  output.lienKet = k[1];
} else if (viec === 'otp') {
  // Mã OTP mới nhất gửi tới SDT (tin SMS trong hộp thư giả lập), tạo sau lúc gọi trừ TU_GIAY giây
  var tu = luc - 1000 * Number(typeof TU_GIAY !== 'undefined' ? TU_GIAY : 120);
  output.otp = tinMoi(SDT.slice(1), tu, /\b(\d{6})\b/)[1];
} else if (viec === 'tem') {
  // URL tem có chữ ký (preview của đợt tem) cho các loại tem demo-data tạo, đổi thành deep link của app
  var s = dangNhap('admin@htx-demo.local');
  var dot = docJson(goi(s, 'GET', '/label/batches?size=100'));
  dot = dot.items || dot;
  var chon = {
    // Đợt tem theo lô tạo kèm lô P-2026-0001 nên kích hoạt xong ở ACTIVATED, không qua ASSIGNED (đo sau demo-data
    // 23:39); URL dạng /01/08931234560010/10/P-2026-0001?s=…&v=1
    lo: function (b) { return b.kind === 'LOT' && b.productName === 'Bưởi da xanh' && !!b.lotCode && (b.status === 'ACTIVATED' || b.status === 'ASSIGNED'); },
    thuHoi: function (b) { return b.status === 'REVOKED'; },
    chuaKichHoat: function (b) { return b.status === 'CREATED'; },
    sauRieng: function (b) { return b.status === 'ASSIGNED' && /Sầu riêng/i.test(b.productName || ''); },
  };
  var tem = {};
  for (var ten in chon) {
    var b = dot.filter(chon[ten])[0];
    if (!b) throw new Error('Không thấy đợt tem "' + ten + '" (đã chạy demo-data.mjs chưa?)');
    var url = docJson(goi(s, 'GET', '/label/batches/' + b.id + '/preview')).url;
    tem[ten] = linkApp(url.replace(/^https?:\/\/[^/]+/, ''));
  }
  // Tem bị sửa chữ ký: đổi một ký tự của tham số s
  tem.suaChuKy = tem.lo.replace(/([?&]s=)(.)/, function (_, a, c) { return a + (c === 'A' ? 'B' : 'A'); });
  output.tem = tem;
} else {
  throw new Error('VIEC lạ: ' + viec);
}
