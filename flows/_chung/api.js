// Dựng tiền điều kiện và đọc dữ liệu thử qua API của bản đang chạy (V up). Chỉ dùng cho tiền điều kiện và
// dữ liệu đầu vào (mã tem, liên kết trong thư, mã OTP), không thay cho bước cần chứng minh trên app.
// Gọi: - runScript: {file: ../_chung/api.js, env: {VIEC: <việc>, ...}}; kết quả để ở output.<tên>.
// API mặc định http://localhost:54000/api (cổng đầu tiên verify.mjs chọn); đè bằng `-e API=<url>`.
var GOC = (typeof API !== 'undefined' && API) ? API : 'http://localhost:54000/api';
var XSRF = 'kiemthu-xsrf';
var HTX_B = '00000000-0000-7000-8000-000000000002'; // id cố định trong seed R__seed_dev
// Khu NH: id cố định trong seed R__seed_dev (đã đối chiếu với API của bản đang chạy).
var NH_001 = '00000000-0000-7000-8010-000000000001'; // Hoàng Văn Nông Hộ (tài khoản nongho@htx-demo.local)
var NH_002 = '00000000-0000-7000-8010-000000000002'; // Trần Văn Hộ Khác
var THUA_NH_001 = ['00000000-0000-7000-8012-000000000001', '00000000-0000-7000-8012-000000000002']; // A-03, A-04
var VUNG_BUOI = '00000000-0000-7000-8011-000000000001';
// Thuốc BVTV đơn vị HTX Thí điểm dùng được, kèm trạng thái và thời gian cách ly gốc của seed (để trả lại sau
// ca TC-MB-NH-02-16). `chung: true` là vật tư dùng chung (sửa ở khu Nền tảng), false là vật tư riêng của đơn vị.
// Phải ghi lại cả `cachLy`: chuyển sang Cấm thì máy chủ xóa luôn thời gian cách ly (MaterialRules, AF01), nên
// lúc mở lại không đọc được giá trị cũ từ API nữa.
var THUOC = [
  { id: '00000000-0000-7000-8001-000000000001', chung: true, goc: 'ALLOWED', cachLy: 7 },              // [Tên thuốc A]
  { id: '00000000-0000-7000-8001-000000000002', chung: true, goc: 'ALLOWED', cachLy: 14 },             // [Tên thuốc B]
  { id: '00000000-0000-7000-8001-000000000004', chung: true, goc: 'ALLOWED', cachLy: 21 },             // [Tên thuốc D]
  { id: '00000000-0000-7000-8001-000000000003', chung: false, goc: 'ALLOWED', cachLy: 3 },             // [Tên thuốc C]
  { id: '00000000-0000-7000-8001-000000000006', chung: false, goc: 'RESTRICTED_ORGANIC', cachLy: 10 }, // [Tên thuốc F]
];

function goi(phien, method, path, body) {
  var headers = { 'Cookie': 'XSRF-TOKEN=' + XSRF + (phien ? '; agri_at=' + phien : ''), 'X-XSRF-TOKEN': XSRF };
  var opts = { headers: headers };
  if (method !== 'GET') {
    // http.post của Maestro bắt buộc có thân; lệnh không cần thân (mở lại đơn vị) gửi {}
    headers['Content-Type'] = 'application/json';
    opts.body = JSON.stringify(body === undefined ? {} : body);
  }
  var r = method === 'GET' ? http.get(GOC + path, opts)
    : method === 'PUT' ? http.put(GOC + path, opts)
      : http.post(GOC + path, opts);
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
} else if (viec === 'bat-nhac') {
  // Tiền điều kiện "lịch nhắc hết cách ly của vụ VU đang bật" (như seed), để TC-MB-NH-03-09 chạy lại được
  // dù lần trước dừng giữa chừng lúc công tắc đang tắt.
  var pNh = dangNhap('nongho@htx-demo.local');
  output.nhac = docJson(goi(pNh, 'PUT', '/diary/farmer/seasons/' + VU + '/reminder', { enabled: true })).enabled;
} else if (viec === 'dong-bao-htx') {
  // Tiền điều kiện "chưa có yêu cầu kiểm tra ngày phun đang mở" cho nhật ký phun PHUN: HTX đóng yêu cầu còn
  // mở (UC_NK_03 MF03). Gửi yêu cầu là thao tác một chiều của nông hộ, nên TC-MB-NH-03-11 tự dọn ở đầu ca.
  var pD = dangNhap('admin@htx-demo.local');
  var ct = docJson(goi(pD, 'GET', '/diary/review/entries/' + PHUN)).checkRequest;
  if (ct) goi(pD, 'POST', '/diary/review/check-requests/' + ct.id + '/close', { reason: 'Dọn tiền điều kiện cho ca kiểm thử TC-MB-NH-03-11; ngày phun giữ nguyên.' });
  output.conMo = !!docJson(goi(pD, 'GET', '/diary/review/entries/' + PHUN)).checkRequest;
} else if (viec === 'dong-ho') {
  // Ghim "hôm nay" của máy chủ sang NGAY (yyyy-MM-dd); NGAY rỗng thì trả về giờ thật. Chỉ đổi ngày, không
  // đổi dữ liệu, nên ca nào ghim thì phải trả lại ngay trong onFlowComplete.
  var ngay = (typeof NGAY !== 'undefined' && NGAY) ? NGAY : null;
  output.homNay = docJson(goi(null, 'PUT', '/dev/clock', { today: ngay })).today;
} else if (viec === 'cam-het-thuoc' || viec === 'mo-lai-thuoc') {
  // Chuyển mọi thuốc BVTV đơn vị dùng được sang Cấm (tiền điều kiện TC-MB-NH-02-16) rồi trả lại trạng thái
  // gốc của seed. Vật tư dùng chung sửa bằng tài khoản nền tảng, vật tư riêng bằng quản trị HTX.
  var pNen = dangNhap('platform@agri.local');
  var pHtx = dangNhap('admin@htx-demo.local');
  var conPhep = 0;
  for (var i = 0; i < THUOC.length; i++) {
    var t = THUOC[i];
    var phien = t.chung ? pNen : pHtx;
    var duong = (t.chung ? '/nen-tang/catalog/materials/' : '/catalog/materials/') + t.id;
    var cu = docJson(goi(pHtx, 'GET', '/catalog/materials/' + t.id)); // đơn vị đọc được cả vật tư dùng chung
    var cam = viec === 'cam-het-thuoc';
    var moi = cam ? 'BANNED' : t.goc;
    if (cu.status !== moi) {
      goi(phien, 'PUT', duong, {
        type: cu.type, name: cu.name, activeIngredient: cu.activeIngredient,
        category: cu.category, phiDays: cam ? null : t.cachLy, unit: cu.unit, status: moi,
      });
    }
    if (docJson(goi(pHtx, 'GET', '/catalog/materials/' + t.id)).status !== 'BANNED') conPhep++;
  }
  output.conPhep = conPhep; // 0 sau 'cam-het-thuoc', 5 sau 'mo-lai-thuoc'
} else if (viec === 'chuyen-thua' || viec === 'tra-thua') {
  // Chuyển A-03, A-04 sang NH-002 (tiền điều kiện "nông hộ không còn thửa", TC-MB-NH-01-04) rồi trả lại
  // NH-001. PUT /farmarea/plots giữ nguyên vụ đang chạy khi tên vụ và quy trình không đổi (PlotService.update),
  // nên seasonId, nhật ký và lịch nhắc không đổi. Gửi lại nguyên mã, ranh, tên vụ và quy trình đang có.
  var pA = dangNhap('admin@htx-demo.local');
  var chu = viec === 'chuyen-thua' ? NH_002 : NH_001;
  var thua = docJson(goi(pA, 'GET', '/farmarea/facilities/' + VUNG_BUOI + '/plots'));
  for (var j = 0; j < thua.length; j++) {
    var o = thua[j];
    if (THUA_NH_001.indexOf(o.id) < 0 || o.farmerId === chu) continue;
    goi(pA, 'PUT', '/farmarea/plots/' + o.id, {
      code: o.code, farmerId: chu, seasonName: o.seasonName, templateId: o.templateId, boundary: o.boundary,
    });
  }
  var sau = docJson(goi(pA, 'GET', '/farmarea/facilities/' + VUNG_BUOI + '/plots'));
  var cua001 = 0;
  for (var k = 0; k < sau.length; k++) if (sau[k].farmerId === NH_001) cua001++;
  output.soThuaNH001 = cua001; // 0 sau 'chuyen-thua', 2 sau 'tra-thua'
} else if (viec === 'xoa-vat-tu-ten') {
  // Dọn vật tư riêng do ca SX tạo (TC-MB-SX-12-03, TC-MB-SX-12-11) theo đúng tên thương mại TEN.
  var pVt = dangNhap('admin@htx-demo.local');
  var loaiVt = ['PESTICIDE', 'FERTILIZER', 'SEED', 'OTHER'];
  var daXoa = 0;
  for (var li = 0; li < loaiVt.length; li++) {
    var dsVt = docJson(goi(pVt, 'GET', '/catalog/materials?type=' + loaiVt[li] + '&page=1&pageSize=100'));
    var itemsVt = dsVt.items || dsVt || [];
    for (var vi = 0; vi < itemsVt.length; vi++) {
      var mVt = itemsVt[vi];
      if (!mVt.shared && mVt.name === TEN) {
        var rDel = http.delete(GOC + '/catalog/materials/' + mVt.id, {
          headers: { 'Cookie': 'XSRF-TOKEN=' + XSRF + '; agri_at=' + pVt, 'X-XSRF-TOKEN': XSRF },
        });
        if (rDel.status >= 400) throw new Error('DELETE /catalog/materials/' + mVt.id + ' → ' + rDel.status + ': ' + rDel.body);
        daXoa++;
      }
    }
  }
  output.daXoa = daXoa;
} else if (viec === 'dem-audit-cccd') {
  // Đếm số bản ghi audit log `nong_ho.xem_cccd` cho nông hộ có họ tên DOI_TUONG (dùng cho TC-MB-SX-07-04).
  var pAu = dangNhap('admin@htx-demo.local');
  var dsNh = docJson(goi(pAu, 'GET', '/farmer/farmers'));
  var itemsNh = dsNh.items || dsNh || [];
  var targetId = '';
  for (var ni = 0; ni < itemsNh.length; ni++) {
    if (itemsNh[ni].fullName === DOI_TUONG) { targetId = itemsNh[ni].id; break; }
  }
  if (!targetId) throw new Error('Không tìm thấy nông hộ ' + DOI_TUONG);
  var au = docJson(goi(pAu, 'GET', '/auditlog/entries?size=100'));
  var rowsAu = au.items || au || [];
  var demAu = 0;
  for (var ai = 0; ai < rowsAu.length; ai++) {
    var rowAu = rowsAu[ai];
    if (rowAu.action === 'nong_ho.xem_cccd' && rowAu.entityId === targetId) demAu++;
  }
  output.soAudit = demAu;
} else if (viec === 'dam-bao-vung-kt') {
  // Dựng tiền điều kiện idempotent cho khu SX: "Vùng xoài Kiểm thử" (MSVT VT-KT-XOAI, GROWING_AREA)
  // kèm thửa "T-01" (Vụ Thu 2026, Quy trình VietGAP bưởi (mẫu)). Nếu TC-MB-SX-04-17 đổi sang WAREHOUSE thì trả về GROWING_AREA.
  var pVg = dangNhap('admin@htx-demo.local');
  var ranhVung = [[106.35, 10.22], [106.37, 10.22], [106.37, 10.24], [106.35, 10.24]];
  var ranhThua = [[106.355, 10.225], [106.365, 10.225], [106.365, 10.235], [106.355, 10.235]];
  var dsF = docJson(goi(pVg, 'GET', '/farmarea/facilities')) || [];
  var vung = null;
  for (var fi = 0; fi < dsF.length; fi++) {
    if (dsF[fi].name === 'Vùng xoài Kiểm thử') { vung = dsF[fi]; break; }
  }
  if (!vung) {
    vung = docJson(goi(pVg, 'POST', '/farmarea/facilities', {
      type: 'GROWING_AREA', name: 'Vùng xoài Kiểm thử', msvt: 'VT-KT-XOAI', crop: 'Xoài', boundary: ranhVung,
    }));
  } else if (vung.type !== 'GROWING_AREA') {
    vung = docJson(goi(pVg, 'PUT', '/farmarea/facilities/' + vung.id, {
      type: 'GROWING_AREA', name: 'Vùng xoài Kiểm thử', msvt: 'VT-KT-XOAI', crop: 'Xoài', boundary: vung.boundary && vung.boundary.length >= 3 ? vung.boundary : ranhVung,
    }));
  }
  var dsP = docJson(goi(pVg, 'GET', '/farmarea/facilities/' + vung.id + '/plots')) || [];
  var thuaKt = null;
  for (var pi = 0; pi < dsP.length; pi++) {
    if (dsP[pi].code === 'T-01') { thuaKt = dsP[pi]; break; }
  }
  if (!thuaKt) {
    thuaKt = docJson(goi(pVg, 'POST', '/farmarea/facilities/' + vung.id + '/plots', {
      code: 'T-01', seasonName: 'Vụ Thu 2026', templateId: '00000000-0000-7000-8014-000000000001', boundary: ranhThua,
    }));
  } else if (!thuaKt.seasonName) {
    thuaKt = docJson(goi(pVg, 'PUT', '/farmarea/plots/' + thuaKt.id, {
      code: 'T-01', farmerId: thuaKt.farmerId || undefined, seasonName: 'Vụ Thu 2026',
      templateId: '00000000-0000-7000-8014-000000000001', boundary: thuaKt.boundary,
    }));
  }
  output.vungId = vung.id;
  output.thuaId = thuaKt.id;
} else if (viec === 'dam-bao-sp-kt') {
  // Dựng sản phẩm "Bưởi Kiểm thử" chưa có lô (tiền điều kiện TC-MB-SX-19-06), idempotent.
  var pSp = dangNhap('admin@htx-demo.local');
  var dsSp = docJson(goi(pSp, 'GET', '/product/products')) || [];
  var spKt = null;
  for (var si = 0; si < dsSp.length; si++) {
    if (dsSp[si].name === 'Bưởi Kiểm thử') { spKt = dsSp[si]; break; }
  }
  if (!spKt) {
    spKt = docJson(goi(pSp, 'POST', '/product/products', {
      name: 'Bưởi Kiểm thử', gtin: '8931234560997', facilityIds: [],
    }));
  }
  output.spId = spKt.id;
} else if (viec === 'giai-phong-gtin') {
  // Nếu đã có sản phẩm mang GTIN (ví dụ 96385074 của TC-MB-SX-17-03 sau lần chạy trước), đổi GTIN của nó sang
  // một GTIN-13 hợp lệ mới để ca chạy lại không bị chặn trùng GTIN.
  var pG = dangNhap('admin@htx-demo.local');
  var dsG = docJson(goi(pG, 'GET', '/product/products')) || [];
  var trung = null;
  for (var gi = 0; gi < dsG.length; gi++) {
    if (dsG[gi].gtin === GTIN) { trung = dsG[gi]; break; }
  }
  if (trung) {
    var ctG = docJson(goi(pG, 'GET', '/product/products/' + trung.id));
    var base12 = '893999' + String(Date.now()).slice(-6);
    var sumG = 0;
    for (var d = 0; d < 12; d++) sumG += Number(base12.charAt(d)) * (d % 2 === 0 ? 1 : 3);
    var chk = (10 - (sumG % 10)) % 10;
    var gtinMoi = base12 + String(chk);
    goi(pG, 'PUT', '/product/products/' + trung.id, {
      name: ctG.name, gtin: gtinMoi, packaging: ctG.packaging || undefined,
      shelfLifeDays: ctG.shelfLifeDays || undefined, templateId: ctG.templateId || undefined,
      facilityIds: ctG.facilityIds || [], imageId: ctG.imageId || undefined,
    });
    output.daDoi = gtinMoi;
  } else {
    output.daDoi = '';
  }
} else {
  throw new Error('VIEC lạ: ' + viec);
}
