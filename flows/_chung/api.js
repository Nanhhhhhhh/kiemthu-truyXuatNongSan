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
  if (method !== 'GET' && method !== 'DELETE') {
    // http.post của Maestro bắt buộc có thân; lệnh không cần thân (mở lại đơn vị) gửi {}
    headers['Content-Type'] = 'application/json';
    opts.body = JSON.stringify(body === undefined ? {} : body);
  }
  var r = method === 'GET' ? http.get(GOC + path, opts)
    : method === 'PUT' ? http.put(GOC + path, opts)
      : method === 'DELETE' ? http.delete(GOC + path, opts)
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

function congNgayIso(iso, delta) {
  var p = iso.split('-');
  var d = new Date(Date.UTC(Number(p[0]), Number(p[1]) - 1, Number(p[2]) + delta));
  var mm = String(d.getUTCMonth() + 1); if (mm.length < 2) mm = '0' + mm;
  var dd = String(d.getUTCDate()); if (dd.length < 2) dd = '0' + dd;
  return d.getUTCFullYear() + '-' + mm + '-' + dd;
}

function isoSangVn(iso) {
  var p = iso.split('-');
  return p[2] + '/' + p[1] + '/' + p[0];
}

function hoSoPayload(p, overrides) {
  var body = {
    name: p.name, entityType: p.entityType, taxCode: p.taxCode,
    businessRegNo: p.businessRegNo || undefined,
    businessRegIssuedOn: p.businessRegIssuedOn || undefined,
    representative: p.representative || undefined,
    phone: p.phone || undefined, email: p.email || undefined,
    address: p.address || undefined,
    gs1CompanyPrefix: p.gs1CompanyPrefix || undefined,
    gln: p.gln || undefined,
    logoFileId: p.logo ? p.logo.id : undefined,
    businessRegFileId: p.businessRegFile ? p.businessRegFile.id : undefined,
  };
  if (overrides) for (var k in overrides) body[k] = overrides[k];
  return body;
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
} else if (viec === 'mo-khoa-tai-khoan') {
  var pMk = dangNhap('admin@htx-demo.local');
  var dsMk = docJson(goi(pMk, 'GET', '/iam/users')) || [];
  var stMk = '';
  for (var mki = 0; mki < dsMk.length; mki++) {
    if (dsMk[mki].email === EMAIL) {
      if (dsMk[mki].status === 'LOCKED') goi(pMk, 'POST', '/iam/users/' + dsMk[mki].id + '/unlock', {});
      stMk = 'ACTIVE';
      break;
    }
  }
  output.trangThai = stMk;
} else if (viec === 'dat-ten-tai-khoan') {
  var pDt = dangNhap('admin@htx-demo.local');
  var dsDt = docJson(goi(pDt, 'GET', '/iam/users')) || [];
  for (var dti = 0; dti < dsDt.length; dti++) {
    var uDt = dsDt[dti];
    if (uDt.email === EMAIL) {
      if (uDt.fullName !== TEN || uDt.roleKey !== VAI_TRO) {
        goi(pDt, 'PUT', '/iam/users/' + uDt.id, { fullName: TEN, roleKey: VAI_TRO });
      }
      break;
    }
  }
  output.ten = TEN;
} else if (viec === 'ghi-sua-ho-so') {
  var pHs = dangNhap('admin@htx-demo.local');
  var curHs = docJson(goi(pHs, 'GET', '/tenant/profile'));
  var origAddr = curHs.address || 'Bến Tre';
  goi(pHs, 'PUT', '/tenant/profile', hoSoPayload(curHs, { address: origAddr + ' (kt)' }));
  var curHs2 = docJson(goi(pHs, 'GET', '/tenant/profile'));
  goi(pHs, 'PUT', '/tenant/profile', hoSoPayload(curHs2, { address: origAddr }));
  output.daGhi = true;
} else if (viec === 'ghi-doi-vai-tro') {
  var pDv = dangNhap('admin@htx-demo.local');
  var dsDv = docJson(goi(pDv, 'GET', '/iam/users')) || [];
  for (var dvi = 0; dvi < dsDv.length; dvi++) {
    var uDv = dsDv[dvi];
    if (uDv.email === EMAIL) {
      goi(pDv, 'PUT', '/iam/users/' + uDv.id, { fullName: uDv.fullName, roleKey: VAI_TRO_TAM });
      goi(pDv, 'PUT', '/iam/users/' + uDv.id, { fullName: uDv.fullName, roleKey: VAI_TRO_GOC });
      break;
    }
  }
  output.daGhi = true;
} else if (viec === 'bat-vat-tu-chung') {
  var pBv = dangNhap('platform@agri.local');
  goi(pBv, 'PUT', '/nen-tang/catalog/materials/' + VAT_TU + '/active', { active: true });
  output.active = true;
} else if (viec === 'phun-cho-duyet') {
  var pPc = dangNhap('nongho@htx-demo.local');
  var dsPc = docJson(goi(pPc, 'GET', '/diary/farmer/seasons/' + SEASON + '/entries')) || [];
  var itemsPc = dsPc.items || dsPc;
  var fileIdPc = '';
  for (var pci = 0; pci < itemsPc.length && !fileIdPc; pci++) {
    var ctPc = docJson(goi(pPc, 'GET', '/diary/farmer/entries/' + itemsPc[pci].id));
    if (ctPc && ctPc.photos && ctPc.photos.length) fileIdPc = ctPc.photos[0].fileId || ctPc.photos[0].id;
  }
  if (!fileIdPc) throw new Error('Không tìm thấy fileId ảnh mẫu trong vụ ' + SEASON);
  var nowIso = new Date().toISOString();
  var resPc = docJson(goi(pPc, 'POST', '/diary/farmer/seasons/' + SEASON + '/entries', {
    bizStep: 'spraying',
    clientId: 'kt-phun-' + Date.now(),
    startedAt: nowIso,
    sentAt: nowIso,
    values: { thuoc: THUOC_ID, lieu: '25 ml/bình 16 lít', nuoc: 16 },
    photos: [{ fileId: fileIdPc, lat: 10.2405, lng: 106.3767, takenAt: nowIso }],
  }));
  output.trangThai = resPc.status;
} else if (viec === 'tra-ho-so-gln') {
  var pTg = dangNhap('admin@htx-demo.local');
  var curTg = docJson(goi(pTg, 'GET', '/tenant/profile'));
  if (curTg.gln !== '8931234560003') {
    goi(pTg, 'PUT', '/tenant/profile', hoSoPayload(curTg, { gln: '8931234560003' }));
  }
  output.gln = '8931234560003';
} else if (viec === 'bai-viet-mau') {
  var dsBv = docJson(goi(null, 'GET', '/public/articles?limit=1')) || [];
  var itemsBv = dsBv.items || dsBv;
  if (itemsBv.length > 0) {
    output.baiVietSlug = itemsBv[0].slug;
  } else {
    var pBvm = dangNhap('platform@agri.local');
    var taoBv = docJson(goi(pBvm, 'POST', '/nen-tang/articles', {
      title: 'Bài viết mẫu kiểm tương thích',
      summary: 'Tóm tắt kiểm bố cục 320px.',
      body: 'Nội dung kiểm tra hiển thị chi tiết bài viết trên màn hình nhỏ 320x640.',
      published: true,
      featured: false,
    }));
    output.baiVietSlug = taoBv.slug;
  }
} else if (viec === 'xoa-bai-viet-mau') {
  var pXb = dangNhap('platform@agri.local');
  var dsXb = docJson(goi(pXb, 'GET', '/nen-tang/articles')) || [];
  var itemsXb = dsXb.items || dsXb;
  for (var xbi = 0; xbi < itemsXb.length; xbi++) {
    if (itemsXb[xbi].title === 'Bài viết mẫu kiểm tương thích') {
      goi(pXb, 'DELETE', '/nen-tang/articles/' + itemsXb[xbi].id);
    }
  }
  output.daXoa = true;
} else if (viec === 'ql-ngay') {
  var clk = docJson(goi(null, 'GET', '/dev/clock'));
  var td = clk.today;
  output.ngayMaiVn = isoSangVn(congNgayIso(td, 1));
  output.tru2Vn = isoSangVn(congNgayIso(td, -2));
  output.tru35DateTime = congNgayIso(td, -35) + 'T08:30';
} else if (viec === 'ql-lay-du-lieu') {
  var pQl = dangNhap('admin@htx-demo.local');
  var pQlB = dangNhap('admin@htx-b.local');
  var pf = docJson(goi(pQl, 'GET', '/diary/proxy/farmers')) || [];
  for (var pfi = 0; pfi < pf.length; pfi++) {
    if (pf[pfi].fullName === 'Lê Văn Hùng') {
      output.farmerA06 = pf[pfi].id;
      var pl = docJson(goi(pQl, 'GET', '/diary/proxy/farmers/' + pf[pfi].id + '/plots')) || [];
      pl = pl.items || pl;
      for (var pli = 0; pli < pl.length; pli++) {
        if (pl[pli].plotCode === 'A-06') { output.seasonA06 = pl[pli].seasonId; break; }
      }
      break;
    }
  }
  var lotsQl = (docJson(goi(pQl, 'GET', '/lot/lots?page=1&pageSize=100')) || {}).items || [];
  if (lotsQl.length > 0) output.loDau = lotsQl[0].code;
  if (lotsQl.length > 1) output.loKhacDau = lotsQl[1].code;
  for (var lqi = 0; lqi < lotsQl.length; lqi++) {
    var lq = lotsQl[lqi];
    if (lq.plotCode === 'A-05' && Number(lq.quantityKg) === 700 && lq.status === 'SPLIT') {
      output.loA05_700Id = lq.id; output.loA05_700Code = lq.code;
    }
    if (lq.plotCode === 'A-03' && Number(lq.quantityKg) === 1200 && lq.status === 'CLOSED') {
      output.loA03_1200Id = lq.id; output.loA03_1200Code = lq.code;
    }
  }
  var pkQl = (docJson(goi(pQl, 'GET', '/lot/lots/packed?page=1&pageSize=100')) || {}).items || [];
  if (pkQl.length > 0) output.loSpDau = pkQl[0].code;
  if (pkQl.length > 1) output.loSpKhacDau = pkQl[1].code;
  for (var pki = 0; pki < pkQl.length; pki++) {
    var pk = pkQl[pki];
    if (pk.productName === 'Bưởi da xanh' && pk.sourceCodes && pk.sourceCodes.length === 2) {
      output.loSp2LoId = pk.id;
    }
    if (pk.productName === 'Bưởi da xanh' && pk.sourceCodes && pk.sourceCodes.length === 1) {
      output.loSpA05Id = pk.id; output.loSpA05Code = pk.code;
    }
  }
  var btQl = (docJson(goi(pQl, 'GET', '/label/batches?page=1&pageSize=100')) || {}).items || [];
  if (btQl.length > 0) output.dotDau = btQl[0].code;
  if (btQl.length > 1) output.dotKhacDau = btQl[1].code;
  for (var bti = 0; bti < btQl.length; bti++) {
    var bt = btQl[bti];
    if (bt.kind === 'LOT' && Number(bt.quantity) === 1800) { output.dot1800Id = bt.id; output.dot1800Code = bt.code; }
    if (bt.kind === 'SERIAL' && Number(bt.quantity) === 40 && bt.status === 'ASSIGNED') { output.dot40Id = bt.id; output.dot40Code = bt.code; }
    if (Number(bt.quantity) === 10 && bt.status === 'REVOKED') { output.dot10ThuHoiId = bt.id; output.dot10ThuHoiCode = bt.code; }
    if (bt.kind === 'SSCC' && !output.urlTemSscc) {
      output.urlTemSscc = docJson(goi(pQl, 'GET', '/label/batches/' + bt.id + '/preview')).url;
    }
  }
  var alA = (docJson(goi(pQl, 'GET', '/label/alerts')) || {}).items || [];
  for (var ali = 0; ali < alA.length; ali++) {
    var al = alA[ali];
    if (al.kind === 'FREQUENT_SCAN' && al.productName === 'Bưởi da xanh' && !output.cbSerialId) {
      output.cbSerialId = al.id;
      if (al.lastUrl) output.urlTemCbSerial = al.lastUrl;
    }
    if (al.status === 'INVESTIGATING' && !output.cbDangDieuTraId) output.cbDangDieuTraId = al.id;
  }
  if (!output.urlTemCbSerial && output.dot40Id) {
    output.urlTemCbSerial = docJson(goi(pQl, 'GET', '/label/batches/' + output.dot40Id + '/preview')).url;
  }
  var alB = (docJson(goi(pQlB, 'GET', '/label/alerts')) || {}).items || [];
  for (var bi = 0; bi < alB.length; bi++) {
    if (alB[bi].kind === 'BAD_SIGNATURE') { output.cbHtxBId = alB[bi].id; break; }
  }
} else if (viec === 'ql-vu-rong') {
  var pVr = dangNhap('admin@htx-demo.local');
  var plotsVr = docJson(goi(pVr, 'GET', '/farmarea/facilities/' + VUNG_BUOI + '/plots')) || [];
  var foundVr = false;
  for (var vri = 0; vri < plotsVr.length; vri++) if (plotsVr[vri].code === 'KT-TQ19') foundVr = true;
  if (!foundVr) {
    goi(pVr, 'POST', '/farmarea/facilities/' + VUNG_BUOI + '/plots', {
      code: 'KT-TQ19', farmerId: NH_002, seasonName: 'Vụ rỗng KT 2026',
      templateId: '00000000-0000-7000-8014-000000000001',
      boundary: [[106.3750, 10.2411], [106.3755, 10.2411], [106.3755, 10.2414], [106.3750, 10.2414]],
    });
  }
  output.tenVu = 'Vụ rỗng KT 2026';
} else if (viec === 'ql-tim-nhat-ky') {
  var pNk = dangNhap('admin@htx-demo.local');
  var daDc = (typeof DA_DIEU_CHINH !== 'undefined' && String(DA_DIEU_CHINH) === 'true');
  var coYc = (typeof CO_YEU_CAU_KT !== 'undefined' && String(CO_YEU_CAU_KT) === 'true');
  var dat35 = (typeof DAT_LUONG_35 !== 'undefined' && String(DAT_LUONG_35) === 'true');
  var taoNeu = (typeof TAO_NEU_THIEU !== 'undefined' && String(TAO_NEU_THIEU) === 'true');
  function timNk() {
    var res = (docJson(goi(pNk, 'GET', '/diary/review/entries?tab=' + TAB + '&bizStep=' + BUOC + '&page=1&pageSize=100')) || {}).items || [];
    for (var i = 0; i < res.length; i++) {
      var it = res[i];
      if (it.plotCode !== THUA) continue;
      if (daDc && !it.corrected) continue;
      if (coYc) {
        var dtl = docJson(goi(pNk, 'GET', '/diary/review/entries/' + it.id));
        if (!dtl || !dtl.checkRequest) continue;
      }
      return it.id;
    }
    return '';
  }
  var idNk = timNk();
  if (!idNk && taoNeu && THUA === 'S-01' && BUOC === 'irrigating') {
    var pf2 = docJson(goi(pNk, 'GET', '/diary/proxy/farmers')) || [];
    for (var fi2 = 0; fi2 < pf2.length; fi2++) {
      var pl2 = docJson(goi(pNk, 'GET', '/diary/proxy/farmers/' + pf2[fi2].id + '/plots')) || [];
      pl2 = pl2.items || pl2;
      for (var pi2 = 0; pi2 < pl2.length; pi2++) {
        if (pl2[pi2].plotCode === 'S-01') {
          var clkNk = docJson(goi(null, 'GET', '/dev/clock')).today;
          goi(pNk, 'POST', '/diary/proxy/farmers/' + pf2[fi2].id + '/seasons/' + pl2[pi2].seasonId + '/entries', {
            bizStep: 'irrigating', occurredAt: clkNk + 'T08:00:00Z',
            values: { nguon_nuoc: 'Giếng khoan', luong_nuoc: 10 },
          });
          break;
        }
      }
    }
    idNk = timNk();
  }
  if (!idNk) throw new Error('Không tìm thấy nhật ký TAB=' + TAB + ' BUOC=' + BUOC + ' THUA=' + THUA);
  if (dat35) {
    var dtl35 = docJson(goi(pNk, 'GET', '/diary/review/entries/' + idNk));
    if (dtl35 && dtl35.values && String(dtl35.values.luong) !== '35') {
      goi(pNk, 'POST', '/diary/review/entries/' + idNk + '/adjustments', {
        field: 'luong', value: '35', reason: 'Khôi phục tiền điều kiện kiểm thử 35 kg.',
      });
    }
  }
  output.entryId = idNk;
} else if (viec === 'ql-thua-khong-tuoi') {
  var pKt = dangNhap('admin@htx-demo.local');
  var facsKt = docJson(goi(pKt, 'GET', '/farmarea/facilities')) || [];
  var areaKt = null;
  for (var fki = 0; fki < facsKt.length; fki++) if (facsKt[fki].name === 'Vùng cà phê KT') { areaKt = facsKt[fki]; break; }
  var seasonKt = '';
  if (areaKt) {
    var plsKt = docJson(goi(pKt, 'GET', '/farmarea/facilities/' + areaKt.id + '/plots')) || [];
    for (var pki2 = 0; pki2 < plsKt.length; pki2++) if (plsKt[pki2].code === 'KT-NT02') { seasonKt = plsKt[pki2].seasonId; break; }
  }
  if (!seasonKt) {
    var procs = docJson(goi(pKt, 'GET', '/catalog/procedures')) || [];
    var proc = null;
    for (var pri = 0; pri < procs.length; pri++) if (!procs[pri].shared && procs[pri].crop === 'Cà phê') { proc = procs[pri]; break; }
    if (!proc) {
      proc = docJson(goi(pKt, 'POST', '/catalog/procedures', {
        standard: 'VIETGAP', crop: 'Cà phê', sourceId: '00000000-0000-7000-8014-000000000002',
      }));
    }
    var ctPr = docJson(goi(pKt, 'GET', '/catalog/procedures/' + proc.id));
    var hasIrr = (ctPr.steps || []).some(function (s) { return s.workType === 'irrigating'; });
    var procId = proc.id;
    if (hasIrr) {
      var stepsPr = (ctPr.steps || []).filter(function (s) { return s.workType !== 'irrigating'; });
      var savedPr = docJson(goi(pKt, 'PUT', '/catalog/procedures/' + proc.id, { version: ctPr.version, steps: stepsPr }));
      if (savedPr && savedPr.procedure && savedPr.procedure.id) procId = savedPr.procedure.id;
    }
    if (!areaKt) {
      areaKt = docJson(goi(pKt, 'POST', '/farmarea/facilities', {
        type: 'GROWING_AREA', name: 'Vùng cà phê KT', msvt: 'VT-KT-01', crop: 'Cà phê', certType: 'VIETGAP',
        boundary: [[106.31, 10.20], [106.32, 10.20], [106.32, 10.21], [106.31, 10.21]],
      }));
    }
    var newPl = docJson(goi(pKt, 'POST', '/farmarea/facilities/' + areaKt.id + '/plots', {
      code: 'KT-NT02', farmerId: NH_002, seasonName: 'Vụ KT Cà phê Không Tưới 2026', templateId: procId,
      boundary: [[106.312, 10.202], [106.318, 10.202], [106.318, 10.208], [106.312, 10.208]],
    }));
    seasonKt = newPl.seasonId;
  }
  output.farmerId = NH_002;
  output.seasonId = seasonKt;
} else if (viec === 'ql-tao-lo') {
  var pTl = dangNhap('donggoi@htx-demo.local');
  var ngayTl = (typeof NGAY !== 'undefined' && NGAY) ? NGAY : docJson(goi(null, 'GET', '/dev/clock')).today;
  var slTl = (typeof SAN_LUONG !== 'undefined' && SAN_LUONG) ? Number(SAN_LUONG) : 500;
  var resTl = docJson(goi(pTl, 'POST', '/lot/lots', { seasonId: SEASON_ID, harvestedOn: ngayTl, quantityKg: slTl }));
  output.lotId = resTl.id;
  output.lotCode = resTl.code;
} else if (viec === 'ql-huy-lo') {
  var pHl = dangNhap('admin@htx-demo.local');
  try { goi(pHl, 'POST', '/lot/lots/' + LOT_ID + '/cancel', {}); } catch (e) { /* bỏ qua nếu đã hủy */ }
} else if (viec === 'ql-huy-lo-moi-nhat') {
  var pHm = dangNhap('admin@htx-demo.local');
  var lotsHm = (docJson(goi(pHm, 'GET', '/lot/lots?page=1&pageSize=20')) || {}).items || [];
  for (var hmi = 0; hmi < lotsHm.length; hmi++) {
    var lm = lotsHm[hmi];
    if (lm.status === 'OPEN' && lm.plotCode === THUA && Number(lm.quantityKg) === Number(SAN_LUONG)) {
      goi(pHm, 'POST', '/lot/lots/' + lm.id + '/cancel', {});
      break;
    }
  }
} else if (viec === 'ql-dam-bao-lo-a05-300') {
  var pDa = dangNhap('donggoi@htx-demo.local');
  var srcs = docJson(goi(pDa, 'GET', '/lot/sources')) || [];
  var loA = null;
  for (var sai = 0; sai < srcs.length; sai++) {
    var sc = srcs[sai];
    if (sc.plotCode === 'A-05' && Number(sc.quantityKg) === 300 && sc.packable && sc.splittable && !sc.onHold) { loA = sc; break; }
  }
  if (!loA) {
    var pAdm = dangNhap('admin@htx-demo.local');
    var plsB = docJson(goi(pAdm, 'GET', '/farmarea/facilities/' + VUNG_BUOI + '/plots')) || [];
    var sA05 = '';
    for (var bi2 = 0; bi2 < plsB.length; bi2++) if (plsB[bi2].code === 'A-05') { sA05 = plsB[bi2].seasonId; break; }
    var tdA = docJson(goi(null, 'GET', '/dev/clock')).today;
    loA = docJson(goi(pDa, 'POST', '/lot/lots', { seasonId: sA05, harvestedOn: tdA, quantityKg: 300 }));
  }
  output.lotId = loA.id;
  output.lotA05Code = loA.code;
} else if (viec === 'ql-gan-co-lo-a05') {
  var pGc = dangNhap('admin@htx-demo.local');
  var lotsGc = (docJson(goi(pGc, 'GET', '/lot/lots?page=1&pageSize=100')) || {}).items || [];
  var loHold = null;
  for (var gi2 = 0; gi2 < lotsGc.length; gi2++) {
    if (lotsGc[gi2].plotCode === 'A-05' && Number(lotsGc[gi2].quantityKg) === 300 && lotsGc[gi2].onHold) { loHold = lotsGc[gi2]; break; }
  }
  if (!loHold) {
    var nksGc = (docJson(goi(pGc, 'GET', '/diary/review/entries?tab=APPROVED&bizStep=spraying&page=1&pageSize=100')) || {}).items || [];
    var tdGc = docJson(goi(null, 'GET', '/dev/clock')).today;
    for (var ni2 = 0; ni2 < nksGc.length; ni2++) {
      if (nksGc[ni2].plotCode === 'A-05') {
        goi(pGc, 'POST', '/diary/review/entries/' + nksGc[ni2].id + '/adjustments', {
          field: 'occurredAt', value: congNgayIso(tdGc, -35) + 'T08:30', reason: 'Gắn cờ cách ly A-05 cho kiểm thử.',
        });
        break;
      }
    }
    lotsGc = (docJson(goi(pGc, 'GET', '/lot/lots?page=1&pageSize=100')) || {}).items || [];
    for (var gi3 = 0; gi3 < lotsGc.length; gi3++) {
      if (lotsGc[gi3].plotCode === 'A-05' && Number(lotsGc[gi3].quantityKg) === 300 && lotsGc[gi3].onHold) { loHold = lotsGc[gi3]; break; }
    }
  }
  if (!loHold) throw new Error('Không gắn được cờ cách ly cho lô A-05 300 kg');
  output.lotId = loHold.id;
  output.lotCode = loHold.code;
} else if (viec === 'ql-tra-ngay-phun-a05') {
  var pTn = dangNhap('admin@htx-demo.local');
  var tdTn = docJson(goi(null, 'GET', '/dev/clock')).today;
  var nksTn = (docJson(goi(pTn, 'GET', '/diary/review/entries?tab=APPROVED&bizStep=spraying&page=1&pageSize=100')) || {}).items || [];
  var targetIso = congNgayIso(tdTn, -45) + 'T08:30';
  for (var tni = 0; tni < nksTn.length; tni++) {
    if (nksTn[tni].plotCode === 'A-05') {
      if ((nksTn[tni].occurredAt || '').indexOf(congNgayIso(tdTn, -45)) < 0) {
        goi(pTn, 'POST', '/diary/review/entries/' + nksTn[tni].id + '/adjustments', {
          field: 'occurredAt', value: targetIso, reason: 'Trả ngày phun A-05 về 45 ngày trước sau kiểm thử.',
        });
      }
      break;
    }
  }
  var lotsTn = (docJson(goi(pTn, 'GET', '/lot/lots?page=1&pageSize=100')) || {}).items || [];
  for (var lti = 0; lti < lotsTn.length; lti++) {
    if (lotsTn[lti].plotCode === 'A-05' && lotsTn[lti].onHold) {
      goi(pTn, 'POST', '/lot/lots/' + lotsTn[lti].id + '/release', { reason: 'Dọn tiền điều kiện kiểm thử.' });
    }
  }
} else if (viec === 'ql-dam-bao-dot-tem') {
  var pBt = dangNhap('admin@htx-demo.local');
  var bts = (docJson(goi(pBt, 'GET', '/label/batches?page=1&pageSize=100')) || {}).items || [];
  var foundBt = null;
  for (var bfi = 0; bfi < bts.length; bfi++) {
    if (bts[bfi].kind === LOAI && Number(bts[bfi].quantity) === Number(SO_LUONG) && bts[bfi].status === TRANG_THAI) {
      foundBt = bts[bfi]; break;
    }
  }
  if (!foundBt) {
    var bodyBt = { kind: LOAI, productId: '00000000-0000-7000-8016-000000000001', quantity: Number(SO_LUONG) };
    if (LOAI === 'LOT') {
      var pksBt = (docJson(goi(pBt, 'GET', '/lot/lots/packed?page=1&pageSize=100')) || {}).items || [];
      for (var pbi = 0; pbi < pksBt.length; pbi++) {
        if (pksBt[pbi].productName === 'Bưởi da xanh' && pksBt[pbi].sourceCodes && pksBt[pbi].sourceCodes.length === 2) {
          bodyBt.lotId = pksBt[pbi].id; break;
        }
      }
    }
    foundBt = docJson(goi(pBt, 'POST', '/label/batches', bodyBt));
    if (TRANG_THAI === 'ACTIVATED') {
      goi(pBt, 'POST', '/label/batches/' + foundBt.id + '/activate', {});
    }
  }
  output.batchId = foundBt.id;
  output.batchCode = foundBt.code;
} else if (viec === 'ql-tao-dot-tem-cho-lt09-03') {
  var pL9 = dangNhap('admin@htx-demo.local');
  var tdL9 = docJson(goi(null, 'GET', '/dev/clock')).today;
  var lotsL9 = (docJson(goi(pL9, 'GET', '/lot/lots?page=1&pageSize=100')) || {}).items || [];
  for (var l9i = 0; l9i < lotsL9.length; l9i++) {
    if (lotsL9[l9i].plotCode === 'A-05' && lotsL9[l9i].onHold) {
      goi(pL9, 'POST', '/lot/lots/' + lotsL9[l9i].id + '/release', { reason: 'Dọn cờ trước khi tạo đợt tem LT09-03.' });
    }
  }
  var pksL9 = (docJson(goi(pL9, 'GET', '/lot/lots/packed?page=1&pageSize=100')) || {}).items || [];
  var spA05Id = '';
  for (var pk9 = 0; pk9 < pksL9.length; pk9++) {
    if (pksL9[pk9].productName === 'Bưởi da xanh' && pksL9[pk9].sourceCodes && pksL9[pk9].sourceCodes.length === 1) {
      spA05Id = pksL9[pk9].id; break;
    }
  }
  var btsL9 = (docJson(goi(pL9, 'GET', '/label/batches?page=1&pageSize=100')) || {}).items || [];
  var btL9 = null;
  for (var b9i = 0; b9i < btsL9.length; b9i++) {
    if (btsL9[b9i].kind === 'LOT' && btsL9[b9i].lotId === spA05Id && btsL9[b9i].status === 'CREATED') { btL9 = btsL9[b9i]; break; }
  }
  if (!btL9) {
    btL9 = docJson(goi(pL9, 'POST', '/label/batches', {
      kind: 'LOT', productId: '00000000-0000-7000-8016-000000000001', lotId: spA05Id, quantity: 100,
    }));
  }
  var nksL9 = (docJson(goi(pL9, 'GET', '/diary/review/entries?tab=APPROVED&bizStep=spraying&page=1&pageSize=100')) || {}).items || [];
  for (var n9i = 0; n9i < nksL9.length; n9i++) {
    if (nksL9[n9i].plotCode === 'A-05') {
      goi(pL9, 'POST', '/diary/review/entries/' + nksL9[n9i].id + '/adjustments', {
        field: 'occurredAt', value: congNgayIso(tdL9, -35) + 'T08:30', reason: 'Gắn cờ cách ly A-05 cho kiểm thử LT09-03.',
      });
      break;
    }
  }
  output.batchId = btL9.id;
  output.batchCode = btL9.code;
} else {
  throw new Error('VIEC lạ: ' + viec);
}
