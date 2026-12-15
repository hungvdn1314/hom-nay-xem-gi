#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Hôm Nay Xem Gì - YouTube Auto-Update Engine
Fetches official YouTube RSS feeds for 8 partner channels + real video durations & publish dates.
Updates data.js, youtube_films_catalog.json, and bumps cache-busting query versions in index.html.
"""

import os
import re
import sys
import json
import hashlib
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timedelta, timezone

CHANNELS = [
    {
        "id": "thienphatreview",
        "name": "Thiên Phạt Review",
        "url": "https://www.youtube.com/@thienphatreview",
        "channel_id": "UClqQR_N39TFXI6JTcmbBG2Q"
    },
    {
        "id": "tieuho_review",
        "name": "Tiểu Hồ Review (Dorovietsub)",
        "url": "https://www.youtube.com/@Ti%E1%BB%83u-H%E1%BB%93_Review",
        "channel_id": "UCoygEVORiacAS8QvzBzzMFA"
    },
    {
        "id": "chiuchiusubtv",
        "name": "ChiuChiuSubTV",
        "url": "https://www.youtube.com/@chiuchiusubtv",
        "channel_id": "UCWsKmJAGnozzktv5A-duTaA"
    },
    {
        "id": "melacreview",
        "name": "Mễ Lạc Review",
        "url": "https://www.youtube.com/@M%E1%BB%85L%E1%BA%A1cReview",
        "channel_id": "UCP0FzR9sme0lqUrM3OL_GIQ"
    },
    {
        "id": "thienanhstudio9",
        "name": "Thiên Ảnh Studio",
        "url": "https://www.youtube.com/@thienanhstudio9",
        "channel_id": "UCVFqXLFQKYzCF0lusDImePA"
    },
    {
        "id": "hoathinhmonganh",
        "name": "Mộng Ảnh Studio",
        "url": "https://www.youtube.com/@HoatHinhMongAnh",
        "channel_id": "UCcD7v0pn8RcMdOan9fo4Djw"
    },
    {
        "id": "vanmonggiao",
        "name": "Vân Mộng Studio",
        "url": "https://www.youtube.com/@vanmonggiao",
        "channel_id": "UCwLnjvcUQTB4IDdSMYpYnew"
    },
    {
        "id": "tieusumuoi",
        "name": "Tiểu Sư Muội",
        "url": "https://www.youtube.com/@Tieusumuoi-u3e",
        "channel_id": "UCQBvrD7zKqhK0l11iTN_HgA"
    },
    # --- Auto-discovered & vetted by the 3D Channel Quality Gate (see --discover-channels) ---
    {"id": "hh3dtrungquoc", "name": "Anime 3D Trung Quốc", "url": "https://www.youtube.com/@HH3dTrungQuocAI", "channel_id": "UCX6GJ_ErLHnogg5Xhrvh8_Q"},
    {"id": "zzzphim", "name": "Zzzphim", "url": "https://www.youtube.com/@Zzzphim", "channel_id": "UCkaKs808Jt2Mi9F-HJ0OmuQ"},
    {"id": "gianhireview", "name": "Gia Nhi Review", "url": "https://www.youtube.com/@GiaNhiReview", "channel_id": "UC58tvj8MyrryZ8Cci8nR_KA"},
    {"id": "kasvietsub", "name": "Kas Vietsub", "url": "https://www.youtube.com/@KasVietsub", "channel_id": "UCf-of2R81KFAFki2SkkIsBg"},
    {"id": "mycherrysub", "name": "MyCherrySub", "url": "https://www.youtube.com/@MyCherrySub", "channel_id": "UC_Uo_2YxT471EiDlhJQri7A"},
    {"id": "soradub", "name": "Sora Dub", "url": "https://www.youtube.com/@SoraDub28", "channel_id": "UCWw04AdPsuaf59SSjQHTTnw"},
    {"id": "tieumuoingontinh", "name": "Tiểu Muội Ngôn Tình", "url": "https://www.youtube.com/@TieuMuoiNgonTinh", "channel_id": "UCS06BV2A7a_75mmB-KMjAiw"},
    {"id": "cibiisub", "name": "CibiiSub", "url": "https://www.youtube.com/@CibiiSub-01", "channel_id": "UCoDbjVH_qTL7EvtEkTNpEzw"},
    {"id": "nguyentuongvietsub", "name": "Nguyễn Tường Vietsub", "url": "https://www.youtube.com/@Nguyentuongvietsub", "channel_id": "UC1lnWK-xwvUT1NVNT6N0FRw"},
    {"id": "huyensutieumuoi", "name": "Huyền Sư Tiểu Muội", "url": "https://www.youtube.com/@Huy%E1%BB%81nS%C6%B0Ti%E1%BB%83uMu%E1%BB%99i", "channel_id": "UCitGIROZ_grgO-ki_GZHs2A"},
    {"id": "2ksub", "name": "2K Sub", "url": "https://www.youtube.com/@2KSUB2000", "channel_id": "UCOt427I8MNYQubeVLWqdn_g"},
    {"id": "naophangtutien", "name": "Não Phẳng Tu Tiên", "url": "https://www.youtube.com/@nao-phang", "channel_id": "UCZFxno6YgiW4rIJb534B6TQ"},
    {"id": "hoatrenmay3d", "name": "Hoa Trên Mây", "url": "https://www.youtube.com/@hoatrenmay3D", "channel_id": "UCO9uFz0jJC8YP60gLKwJJJQ"},
    {"id": "hhanime", "name": "HHANIME CHANNEL", "url": "https://www.youtube.com/@hhanimeofficial", "channel_id": "UCP234GZcF-iOcYhImDCLQdQ"},
    {"id": "daudauvietsub", "name": "Đậu Đậu Vietsub", "url": "https://www.youtube.com/@daudau.vietsub", "channel_id": "UCuJieQ2VOPxm1GVKvepWioA"},
    {"id": "godsub", "name": "GodSub", "url": "https://www.youtube.com/@Godsub01", "channel_id": "UCnMTOk0TmPP49n7HMoRe9-w"},
    {"id": "phimzooai", "name": "Phim Zoo AI", "url": "https://www.youtube.com/@PhimZooAI", "channel_id": "UCaJF3EewrPYPb1rHpSUKtDA"},
    {"id": "nhatanhstudio", "name": "Nhật Ảnh Studio", "url": "https://www.youtube.com/@StudioCitraMentari", "channel_id": "UC9ymEAdoYS17Vtkk8B60mCw"},
    {"id": "vananhstudio", "name": "Vạn Ảnh Studio", "url": "https://www.youtube.com/@vananhanhstudio", "channel_id": "UCYjCN2YydxT6UaRlE7t83jQ"},
    {"id": "akatsukireview", "name": "Akatsuki Review", "url": "https://www.youtube.com/@Akatsuki-KT", "channel_id": "UCRkGgoKdH3K05UdgRamBb3Q"},
    {"id": "mianhstudio", "name": "Mị Ảnh Studio", "url": "https://www.youtube.com/@M%E1%BB%8B%E1%BA%A2nhStudio", "channel_id": "UCf6RjHLIxO2DYaH7PR2OvuQ"},
    {"id": "trumphimsinhton", "name": "Trùm Phim Sinh Tồn New", "url": "https://www.youtube.com/@Tr%C3%B9mPhimSinhT%E1%BB%93n1", "channel_id": "UCAJdyl3HED639LTM76i7FcQ"},
    {"id": "sinhtontanthe", "name": "Sinh Tồn Tận Thế", "url": "https://www.youtube.com/@SinhT%E1%BB%93nT%E1%BA%ADnTh%E1%BA%BFNew", "channel_id": "UCHDAV_skG6U-BClpm3ik10Q"},
    {"id": "eggvietsub", "name": "Egg Vietsub", "url": "https://www.youtube.com/@EggVietsub", "channel_id": "UCXeIf2LpGOlWpBPkREGqfVg"},
    {"id": "larasub22", "name": "Lara Sub", "url": "https://www.youtube.com/@larasub22", "channel_id": "UC_bkg5xRmFQJz7g6sodwJFQ"},
    {"id": "mycherrysub2", "name": "Bản Tin Cherry", "url": "https://www.youtube.com/@MyCherrySub2", "channel_id": "UCcmWQRyhWaWCagWSKcTPKtw"},
    {"id": "mycherrysub3", "name": "HiCherrySub", "url": "https://www.youtube.com/@MyCherrySub3", "channel_id": "UCorfR4slA9HETbelKTIJZwg"},
    # --- 11 New Vetted 3D Channels (Audited 2026-12-08) ---
    {"id": "mqvvietsub", "name": "MQV Vietsub", "url": "https://www.youtube.com/@MqvVietSub27", "channel_id": "UC63H0hd7TYb0g2-r18O2yRA"},
    {"id": "bonluvietsub", "name": "Bốn Lù Vietsub", "url": "https://www.youtube.com/@BonLuVietsub", "channel_id": "UCCDau2pXKpK05TaCUVqWP2g"},
    {"id": "cosiisub", "name": "Cosii Sub", "url": "https://www.youtube.com/@CosiiSub", "channel_id": "UC4vFyF6x5KHwsavzlKLTzGg"},
    {"id": "bestsub", "name": "Best Sub", "url": "https://www.youtube.com/@BestSub1", "channel_id": "UCzX_Qc8MtIRB_kPGZefr3oA"},
    {"id": "coitv", "name": "Coi TV", "url": "https://www.youtube.com/@CoiTV.5", "channel_id": "UChsmviQg1Pt07emZp4BL-kQ"},
    {"id": "tusvietsub", "name": "TusVietsub", "url": "https://www.youtube.com/@tusvietsub514", "channel_id": "UCq0ISxfNXLKHFLHfMrTkOAw"},
    {"id": "tieuhotutien", "name": "Tiểu Hồ Tu Tiên", "url": "https://www.youtube.com/@tieuhotutien", "channel_id": "UC7MXf45IPJj4wjDOTEsl6cA"},
    {"id": "konreview", "name": "Kon Review", "url": "https://www.youtube.com/@konrevieww", "channel_id": "UCgRyOKZXjKeSSd8jHoWlTmQ"},
    {"id": "thosubai", "name": "Thỏ Sub – Phim AI Vietsub", "url": "https://www.youtube.com/@ThoSubAI", "channel_id": "UC4O_QSlWy2sgvAW_XV9WREg"},
    {"id": "kaokaovietsub", "name": "KaoKao VIETSUB", "url": "https://www.youtube.com/@KaoKaoVIETSUB", "channel_id": "UCOlpx4_lys4WKbtgEpp-XnQ"},
    {"id": "masterreview", "name": "Master Review", "url": "https://www.youtube.com/@masterreview1st", "channel_id": "UCGA37LHJPHaxmAS0ldUGLqQ"}
]

DISCOVERY_QUERIES = [
    "Studio Full Phần 1 Xuyên Không Thức Tỉnh Hệ Thống",
    "Studio Hoạt Hình 3D Trọn Bộ Thuyết Minh",
    "Review Hoạt Hình 3D Full Mùa 1 Hệ Thống",
    "Full Phần 1 Tu Tiên Nghịch Thiên hoạt hình 3D thuyết minh",
    "Trọn Bộ Hoạt Hình 3D Mạt Thế Trọng Sinh thuyết minh",
]

# Weighted canonical 3D genres (Tier 1 world/theme scores higher than Tier 2 trope modifiers)
GENRE_RULES = [
    ("Tu tiên / Huyền huyễn", 3.0, 1.0, [
        "tu tiên", "tu chân", "đế tôn", "tiên đế", "kiếm tiên", "kiếm thần", "kiếm tông",
        "linh căn", "trúc cơ", "nguyên anh", "kim đan", "độ kiếp", "phi thăng", "lão tổ",
        "sư tôn", "sư muội", "sư huynh", "sư đệ", "sư thúc", "đại sư huynh", "đạo hữu",
        "thánh địa", "tông môn", "tông chủ", "ma tôn", "nữ đế", "thần ma", "thần thánh",
        "trường sinh", "cẩu đạo", "vạn giới", "chư thiên", "đại đế", "thần đỉnh", "hồng hoang",
        "huyền huyễn", "tiên giới", "thần giới", "huyết mạch", "đột phá", "phàm nhân",
        "bất tử", "thiên kiêu", "pháp bảo", "thiên đạo", "tu đạo", "đạo sĩ", "đạo sỹ",
        "thánh nữ", "đại lão", "càn khôn", "luyện khí", "nghịch thiên", "luyện đan",
        "khổ tu", "xuất thế", "trảm thần", "phần quyết", "thần kiếm", "đan đạo", "tiên tôn",
        "kiếm cốt", "huyền giới", "tổ sư", "tổ sư gia", "vô lượng", "bảo tháp", "phàm trần",
        "tu luyện", "vô địch", "cường giả", "chân nhân", "pháp tướng", "chưởng môn", "đan sư",
        "linh tuyền", "thể chất", "bá thể", "đại năng", "hóa thần", "ngưng khí", "hoàng tuyền",
        "giáo chủ", "ngự khí", "thiên kiếp", "lôi kiếp", "đế quốc tu chân", "đan điền", "huyền môn"
    ]),
    ("Quỷ dị / Linh dị", 3.0, 1.0, [
        "quỷ dị", "linh dị", "lệ quỷ", "quái đàm", "quy tắc", "trấn linh", "bắt quỷ",
        "huyền học", "phong thủy", "bói toán", "cương thi", "minh hôn", "diêm quân",
        "tà thần", "yêu ma", "trấn ma", "quỷ thần", "kinh dị", "trừ tà", "thiên sư",
        "xem tướng", "pháp sư", "ngự quỷ", "ngụy nhân", "ác quỷ", "hồn ma", "bóng đè",
        "cõi âm", "quỷ giới", "âm giới", "minh giới", "vớt xác", "nghiệp chướng", "trấn tà",
        "hung trạch", "nhà ma", "oan hồn", "cúng bái"
    ]),
    ("Sinh tồn / Mạt thế", 3.0, 1.0, [
        "mạt thế", "tận thế", "sinh tồn", "zombie", "thiên tai", "băng hà", "cực hàn",
        "huyết nguyệt", "đại hồng thủy", "sương mù", "biển sâu", "đảo hoang", "sa mạc",
        "tích trữ vật tư", "nơi trú ẩn", "bè gỗ", "cao tốc", "chết đói", "cứu thế", "phóng xạ",
        "xa lộ", "đường bộ", "xe tải", "tàu hỏa", "chuyến tàu", "chiến xa"
    ]),
    ("Ngự thú / Tiến hóa", 3.0, 1.0, [
        "ngự thú", "thần sủng", "linh thú", "thú cưng", "khế ước thú", "triệu hồi thú",
        "trùng tộc", "tiến hóa", "đột biến", "thôn phệ", "nuốt chửng", "nuốt thịt", "hóa long",
        "cự long", "bạch xà", "dị thú", "quái thú", "pokémon", "sủng vật", "thú triều", "tinh thể thú"
    ]),
    ("Trò chơi / Phó bản", 3.0, 1.0, [
        "trò chơi", "phó bản", "chuyển chức", "toàn dân", "người chơi", "game", "lãnh chúa",
        "lĩnh chủ", "thẻ bài", "vực sâu", "cày cấp", "boss", "nghề nghiệp",
        "mạnh nhất server", "quân đoàn", "vong linh", "triệu hồi", "top 1 server", "hộp mù",
        "treo máy", "afk", "server", "toàn server", "chiến đội", "kỵ sĩ", "nền văn minh",
        "lãnh địa", "chiếm cứ", "xây dựng căn cứ"
    ]),
    ("Cao võ / Dị năng", 3.0, 1.0, [
        "cao võ", "cao vũ", "võ giả", "võ đạo", "võ hồn", "dị năng", "thức tỉnh năng lực",
        "học viện", "cơ giáp", "tinh tế", "vũ trụ", "khoa huyễn", "siêu phàm", "sát thủ",
        "đặc công", "võ thần", "võ đế", "võ thuật", "tuyệt thế", "cao thủ", "chiến thần",
        "khí huyết", "năng lực", "quyền tu", "thần binh"
    ]),
    ("Đô thị / Ngôn tình", 3.0, 1.0, [
        "đô thị", "tổng tài", "phú nhị đại", "thần hào", "hào môn", "thiên kim", "phu nhân",
        "thất gia", "bạc tỷ", "vợ cũ", "hôn nhân", "ly hôn", "kết hôn", "sủng", "thanh mai",
        "nam thần", "hoa khôi", "bác sĩ", "nghịch tập", "vả mặt", "ở rể", "chàng rể", "phản diện",
        "nữ phụ", "thế thân", "bạch nguyệt quang", "tứ gia", "tam gia", "nhị gia", "bá đạo",
        "đại học", "học đường", "trường học", "nữ tổng", "tài phiệt", "giàu nhất", "đổi đời",
        "tiểu thư", "bạch liên hoa", "tra nam", "bình hoa", "show", "nghệ sĩ", "minh tinh",
        "bạn trai", "bạn gái", "chia tay", "hẹn hò", "tỷ phú", "triệu phú", "chủ tịch",
        "trưởng khoa", "ảnh đế", "ảnh hậu", "showbiz", "trùm trường", "ở ghép", "phá sản",
        "cưng chiều", "nuông chiều", "nữ chính", "nam chính", "pháo hôi", "thanh xuân",
        "thế gia", "thiếu gia", "đại thiếu", "nhị thiếu", "đòi nợ", "shipper", "diva",
        "âm nhạc", "ca sĩ", "ca khúc", "bài hát", "văn sao công", "đạo diễn"
    ]),
    ("Võ hiệp / Cổ trang", 3.0, 1.0, [
        "cổ đại", "cổ trang", "hoàng đế", "vương gia", "thái tử", "hoàng tử", "công chúa",
        "triều đình", "giang hồ", "kiếm hiệp", "võ hiệp", "nương tử", "tướng quân", "phò mã",
        "tể tướng", "trường an", "đại càn", "lưu đày", "khai hoang", "biên ải", "tửu lâu",
        "quán ăn", "hoàng phi", "cung đấu", "nhiếp chính vương", "trấn quốc", "đại tướng quân",
        "hầu tước", "hầu gia", "hầu phủ", "chiến vương", "thế tử", "quận chúa", "vương phi",
        "nhiếp chính", "chạy nạn", "đổi hôn", "gả cho", "phu quân", "biên thành", "kinh thành",
        "nha môn", "thần bổ", "đồ tể", "man di", "chiến trường cổ đại"
    ]),
    ("Hệ thống / Thức tỉnh", 1.5, 0.5, [
        "hệ thống", "thức tỉnh", "bảng trạng thái", "bàn tay vàng", "kim thủ chỉ", "điểm danh",
        "đăng nhập", "mô phỏng", "quay thưởng", "gacha", "rút thẻ", "nâng cấp", "cường hóa",
        "thương thành", "bồi thường", "vạn lần", "tối cường", "cấp sss", "sss+", "sss",
        "bật hack", "hack", "kích hoạt", "thần cấp"
    ]),
    ("Xuyên không / Trọng sinh", 1.5, 0.5, [
        "xuyên không", "trọng sinh", "trùng sinh", "chuyển sinh", "xuyên sách", "xuyên vào",
        "xuyên làm", "xuyên qua", "xuyên tới", "tái sinh", "kiếp trước", "sống lại",
        "xuyên về", "luân hồi", "trở về", "xuyên hai giới", "xuyên tống", "hoán đổi",
        "trở lại", "chuyển thế", "người xuyên việt"
    ]),
]

SUB_GENRE_RULES = [
    ("Sinh tồn xa lộ / Xe cộ", "Sinh tồn / Mạt thế", 3.0, 1.0, [
        "xa lộ", "đường bộ", "cao tốc", "xe tải", "tàu hỏa", "chuyến tàu", "xe buýt",
        "chiến xa", "nhà xe", "đoàn tàu", "nâng cấp xe", "lái xe", "sinh tồn trên xe", "tàu điện"
    ]),
    ("Sinh tồn biển / Đảo hoang", "Sinh tồn / Mạt thế", 3.0, 1.0, [
        "đảo hoang", "biển sâu", "đại dương", "bè gỗ", "hồng thủy", "lũ lụt", "thủy tai",
        "câu cá sinh tồn", "tàu ngầm", "ngư dân", "hải đảo", "biển cả", "sinh tồn trên biển"
    ]),
    ("Kỷ băng hà / Thiên tai", "Sinh tồn / Mạt thế", 3.0, 1.0, [
        "băng hà", "cực hàn", "tuyết trắng", "thiên tai", "tích trữ vật tư", "tích trữ",
        "nơi trú ẩn", "hầm trú ẩn", "căn cứ sinh tồn", "cực nhiệt", "hạn hán",
        "mưa axit", "bão mặt trời", "sương mù", "huyết nguyệt"
    ]),
    ("Zombie / Tang thi", "Sinh tồn / Mạt thế", 3.0, 1.0, [
        "zombie", "tang thi", "xác sống", "virus", "đại dịch", "lây nhiễm", "bùng phát dịch"
    ]),
    ("Đô thị âm nhạc / Showbiz", "Đô thị / Ngôn tình", 3.0, 1.0, [
        "âm nhạc", "ca sĩ", "ca khúc", "bài hát", "minh tinh", "showbiz", "giải trí",
        "ảnh đế", "ảnh hậu", "văn sao công", "đạo diễn", "ca hát", "diva", "nhạc sĩ",
        "diễn viên", "tài năng âm nhạc", "cầm kỳ", "biểu diễn", "sân khấu"
    ]),
    ("Thần hào / Vả mặt", "Đô thị / Ngôn tình", 3.0, 1.0, [
        "thần hào", "hoàn tiền", "vả mặt", "giả nghèo", "đổi đời", "tỷ phú", "triệu phú",
        "bạc tỷ", "đòi nợ", "ở rể", "chàng rể", "trà xanh", "đào mỏ", "phá sản",
        "bạn gái cũ", "vợ cũ", "từ hôn", "hối hận"
    ]),
    ("Tổng tài / Hào môn / Học đường", "Đô thị / Ngôn tình", 3.0, 1.0, [
        "tổng tài", "hào môn", "thiên kim", "tiểu thư", "bá đạo", "thanh mai", "hoa khôi",
        "đại học", "học đường", "cấp 3", "lớp trưởng", "sủng ngọt", "cưng chiều",
        "hôn nhân", "ly hôn", "phu nhân", "trùm trường"
    ]),
    ("Ẩm thực / Thần y / Nghề nghiệp", "Đô thị / Ngôn tình", 3.0, 1.0, [
        "ẩm thực", "quán ăn", "đầu bếp", "thần bếp", "nấu ăn", "vỉa hè", "thần y",
        "bác sĩ", "y thuật", "trồng rau", "làm ruộng", "nông thôn", "shipper",
        "livestream bán hàng", "giáo viên", "hiệu trưởng", "câu cá", "quán cơm", "mở quán"
    ]),
    ("Quy tắc quái đàm / Kinh dị", "Quỷ dị / Linh dị", 3.0, 1.0, [
        "quy tắc", "quái đàm", "kinh dị", "bệnh viện tâm thần", "ngụy nhân",
        "trò chơi tử thần", "trò chơi kinh dị", "phó bản kinh dị", "hung trạch",
        "nhà ma", "chung cư ma", "căn phòng u tối"
    ]),
    ("Đạo sĩ / Trừ tà / Đạo mộ", "Quỷ dị / Linh dị", 3.0, 1.0, [
        "đạo sĩ", "đạo sỹ", "thiên sư", "phong thủy", "xem bói", "bói toán", "bắt quỷ",
        "cương thi", "đạo mộ", "cổ mộ", "lăng mộ", "minh hôn", "địa phủ", "diêm vương",
        "diêm quân", "trừ tà", "vớt xác", "huyền học"
    ]),
    ("Kiếm tu / Tông môn / Cẩu đạo", "Tu tiên / Huyền huyễn", 3.0, 1.0, [
        "kiếm tiên", "kiếm thần", "kiếm tôn", "kiếm tông", "kiếm cốt", "tông môn",
        "thánh địa", "cẩu đạo", "trường sinh", "luyện đan", "độ kiếp", "phi thăng",
        "lão tổ", "nữ đế", "ma tôn", "sư tôn", "linh căn", "tiên đế", "tu tiên"
    ]),
    ("Cung đấu / Triều đình / Cổ đại", "Võ hiệp / Cổ trang", 3.0, 1.0, [
        "hoàng đế", "vương gia", "thái tử", "hoàng tử", "công chúa", "cung đấu",
        "hậu cung", "triều đình", "tướng quân", "nhiếp chính", "hầu phủ", "hầu gia",
        "tam quốc", "đại đường", "đại càn", "lưu đày", "chạy nạn", "cổ đại"
    ]),
    ("Phản diện / Đọc tâm / Hài hước", "Xuyên không / Trọng sinh", 3.0, 1.0, [
        "phản diện", "pháo hôi", "tiếng lòng", "đọc tâm", "tấu hài", "hài hước",
        "nằm lười", "cá mặn", "nhóc tỳ", "manh bảo", "tiểu sư muội", "đoàn sủng", "giả heo ăn hổ"
    ]),
    ("Toàn dân chuyển chức / Lãnh chúa", "Trò chơi / Phó bản", 3.0, 1.0, [
        "chuyển chức", "lãnh chúa", "lĩnh chủ", "toàn dân", "quân đoàn", "vong linh",
        "thẻ bài", "top 1 server", "mạnh nhất server", "phó bản", "cày cấp", "chiến đội", "nghề nghiệp"
    ]),
    ("Tiến hóa quái thú / Ngự thú", "Ngự thú / Tiến hóa", 3.0, 1.0, [
        "ngự thú", "thần sủng", "linh thú", "tiến hóa", "thôn phệ", "trùng tộc",
        "hóa long", "cự long", "bạch xà", "quái thú", "dị thú", "đột biến",
        "nuốt chửng", "khế ước thú", "cá mập", "rắn nhỏ", "hóa rồng"
    ]),
    ("Cơ giáp / Khoa huyễn / Tinh tế", "Cao võ / Dị năng", 3.0, 1.0, [
        "cơ giáp", "tinh tế", "vũ trụ", "khoa huyễn", "chiến hạm", "ngân hà",
        "ngoài hành tinh", "robot", "nền văn minh", "học viện võ", "cao võ"
    ]),
]

PRESERVE_WORDS = {'SSS+', 'SSS', 'SS1', 'SS2', 'SS3', 'P1', 'P2', 'P3', 'P4', 'P5', 'P1-2', 'P1-3', 'P1-4', 'P1-5', 'P1-10', 'AI', '2D', '3D', 'FULL', 'END', 'TOP'}

def soften_caps_title(title):
    if not title:
        return ""
    alpha = [c for c in title if c.isalpha()]
    if not alpha:
        return title
    upper_ratio = sum(1 for c in alpha if c.isupper()) / len(alpha)
    if upper_ratio < 0.75:
        return title
    def soften_segment(seg):
        words = seg.split(' ')
        out = []
        for w in words:
            clean_w = re.sub(r'^[^\w]+|[^\w]+$', '', w)
            if clean_w.upper() in PRESERVE_WORDS or re.match(r'^\d+[Hh]$', clean_w):
                out.append(w)
            elif re.match(r'^(P\d+|TẬP\d+|MÙA\d+)$', clean_w, re.I):
                out.append(w.capitalize())
            else:
                out.append(w.capitalize() if len(clean_w) > 0 else w)
        return ' '.join(out)
    parts = re.split(r'([|\-–—:~]+)', title)
    softened_parts = [soften_segment(p) if i % 2 == 0 else p for i, p in enumerate(parts)]
    return ''.join(softened_parts)

NON_3D_TITLE_REGEX = re.compile(
    r'\b(?:episode|tập)\s*\d{3,}\b|'
    r'ngự thú sư mạnh nhất|the strongest beast tamer|\b2d\b|\baudio\b|'
    r'truyện tranh|review truyện|review manhua|review manga|review manhwa|'
    r'manhua\s*audio|comic\s*audio|audio truyện|đọc truyện|kể truyện|bộ truyện|'
    r'\[phim ngắn\]|\bchap\s*\d+|\bchương\s*\d+|'
    r'nhạc\s*phim\s*(?:cổ\s*phong|không\s*lời)|nhạc\s*không\s*lời|\bost\b|\bbgm\b|'
    r'bản\s*xem\s*trước|thông\s*báo\s*chuyển|sự\s*kiện\s*trực\s*tiếp|\blive\s+stream\b|omlet\s*arcade|\bdtcl\b|'
    r'tượng\s*đất|sa\s*điêu|stickman|hoạt\s*hình\s*2d|\btrailer\b|\bteaser\b|\bshorts?\b',
    flags=re.IGNORECASE
)
VI_DIACRITIC_RE = re.compile(r'[àáạảãâầấậẩẫăằắặẳẵèéẹẻẽêềếệểễìíịỉĩòóọỏõôồốộổỗơờớợởỡùúụủũưừứựửữỳýỵỷỹđ]', re.IGNORECASE)

PREFIX_PATTERN = re.compile(
    r'^(?:\s*(?:'
    r'\[[^\]]*\]|'
    r'【[^】]*】|'
    r'\((?:Phần|Tập|Mùa)\s*\d+[^)]*\)|'
    r'(?:Ful+l\s*)?(?:Phần|Tập|Mùa|P)\s*\d+(?:\s*[-–]\s*(?:P?\s*)?\d+)?\s*[\|\-:]?'
    r')\s*)+',
    flags=re.IGNORECASE
)

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36',
    'Cookie': 'CONSENT=YES+cb.20210328-17-p0.en+FX+100'
}


def parse_iso_utc(iso_str):
    """Parse ISO-8601 string into timezone-aware UTC datetime or None."""
    if not iso_str or not isinstance(iso_str, str):
        return None
    try:
        dt = datetime.fromisoformat(iso_str.replace("Z", "+00:00"))
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.astimezone(timezone.utc)
    except ValueError:
        return None


def max_iso_date(iso_a, iso_b):
    """Return the chronologically newer ISO string between two timestamps."""
    dt_a = parse_iso_utc(iso_a)
    dt_b = parse_iso_utc(iso_b)
    if dt_a and dt_b:
        return iso_a if dt_a >= dt_b else iso_b
    return iso_a or iso_b


def format_total_duration_vi(sec):
    """Format duration in concise Vietnamese (e.g. '6 giờ 29 phút' or '10 phút 58 giây')."""
    if not sec or sec <= 0:
        return "Đang cập nhật"
    h = sec // 3600
    m = (sec % 3600) // 60
    s = sec % 60
    if h > 0:
        return f"{h} giờ {m:02d} phút"
    if m > 0:
        return f"{m} phút {s:02d} giây" if s > 0 else f"{m} phút"
    return f"{s} giây"


def format_part_duration_hms(sec):
    """Format episode duration as H:MM:SS or M:SS."""
    if not sec or sec <= 0:
        return ""
    h = sec // 3600
    m = (sec % 3600) // 60
    s = sec % 60
    if h > 0:
        return f"{h}:{m:02d}:{s:02d}"
    return f"{m}:{s:02d}"


def clean_plot_summary(desc, title="", channel_name=""):
    """Strip bank/donate/subscribe/promo boilerplate from YouTube description to keep story synopsis clean."""
    if not desc:
        return ""
    skip_line_re = re.compile(
        r'ủng hộ kênh|ủng hộ ad|tpbank|ghé shopee|donate ủng hộ|nhớ tăng tốc video|'
        r'ngân hàng|số tài khoản|\bstk\b|chủ tài khoản|vietinbank|vietcombank|mbbank|techcombank|momo\b|'
        r'đăng ký kênh|subscribe|bản quyền|copyright|fair\s*use|liên hệ quảng cáo|tất cả hình ảnh và âm thanh|'
        r'mọi vấn đề|email:|gmail\.com|https?://|^\s*#\w+|zalo:|hagtag|tag:|©|'
        r'chào mừng bạn đến với kênh|tại đây,?\s*bạn sẽ được|tóm tắt nội dung phim hoạt hình 3d|'
        r'review phim hoạt hình 3d trung quốc|cảm ơn các bạn đã xem|nhớ nhấn like|bấm chuông|'
        r'theo dõi kênh|chúc các bạn xem phim vui vẻ|phim hoạt hình 3d thuyết minh trọn bộ từ kênh|'
        r'là kênh chuyên review|xem phần mới ở đây|vấn đề bản quyền|giải quyết nhanh nhất|'
        r'thông số phân loại nội dung|content rating|_{4,}|review và tóm tắt cốt truyện ngắn gọn|'
        r'mục đích giải trí|tình tiết và nhân vật trong video không có thật|minh huạ|minh hoạ|không sở hữu hoàn toàn',
        flags=re.IGNORECASE
    )
    inline_promo_re = re.compile(
        r'(?:Ủng\s*hộ\s*AD|Donate\s*ủng\s*hộ|Nhớ\s*tăng\s*tốc\s*video)[^.!?\n]*[.!?]?\s*',
        flags=re.IGNORECASE
    )
    cleaned_lines = []
    for raw_line in str(desc).splitlines():
        line = raw_line.strip()
        if not line:
            continue
        if skip_line_re.search(line):
            line = inline_promo_re.sub('', line).strip()
            if not line or skip_line_re.search(line):
                continue
        # Strip inline URLs or trailing hashtags
        line = re.sub(r'https?://\S+', '', line).strip()
        line = re.sub(r'\s*#[\wÀ-ỹ]+', '', line).strip()
        if not line:
            continue
        cleaned_lines.append(line)
    summary = " ".join(cleaned_lines)
    summary = re.sub(r'\s+', ' ', summary).strip()
    if len(summary) > 360:
        summary = summary[:357].rsplit(' ', 1)[0] + "..."
    return summary


BANNED_CHANNEL_IDS = {
    "besuastudio", "gavangtutien", "thaolac", "tydemuoi", "thongocstudio",
    "muoimuoilamphim", "thietreview"
}

def is_valid_3d_film_video(title, duration_sec=0, channel_id="", published_at=""):
    """Filter out 2D Manhua Audio episodes, non-Vietnamese uploads, banned channels, <20m clips, and empty titles."""
    if channel_id in BANNED_CHANNEL_IDS:
        return False
    t = title or ""
    if not VI_DIACRITIC_RE.search(t):
        return False
    if duration_sec and 0 < duration_sec < 1200:
        return False
    if channel_id == "chiuchiusubtv" and str(published_at or "").startswith("2025-"):
        return False
    if NON_3D_TITLE_REGEX.search(t):
        return False
    if is_generic_title_segment(t):
        return False
    return True


def infer_genres(title, desc=""):
    t_low = (title or "").lower()
    d_low = (desc or "").lower()
    scored = []
    for genre_name, w_title, w_desc, kws in GENRE_RULES:
        score = 0.0
        for kw in kws:
            if kw in t_low:
                score += w_title
            elif d_low and kw in d_low:
                score += w_desc
        if score > 0:
            scored.append((score, genre_name))
    scored.sort(key=lambda item: item[0], reverse=True)
    matched = [g for _, g in scored[:2]]
    return matched if matched else ["Hoạt hình 3D Chọn Lọc"]


def infer_sub_genres(title, desc=""):
    """Infer up to 3 fine-grained sub-genre niche tags (e.g. 'Sinh tồn xa lộ / Xe cộ', 'Đô thị âm nhạc / Showbiz')."""
    t_low = (title or "").lower()
    d_low = (desc or "").lower()
    scored = []
    for sub_name, _parent, w_title, w_desc, kws in SUB_GENRE_RULES:
        score = 0.0
        for kw in kws:
            if kw in t_low:
                score += w_title
            elif d_low and kw in d_low:
                score += w_desc
        if score > 0:
            scored.append((score, sub_name))
    scored.sort(key=lambda item: item[0], reverse=True)
    return [sg for _, sg in scored[:3]]


CHANNEL_SUFFIX_RE = re.compile(
    r'\s*(?:[\|\-]\s*(?:'
    r'Kas\s*Vietsub|MyCherrySub|Sora\s*Dub|CibiiSub|Đậu\s*Đậu\s*Vietsub|GodSub|'
    r'Win\s*Vietsub|Thế\s*Vietsub|Vietsub\s*Phim|Thiết\s*Review|Hải\s*Anh\s*Vietsub|'
    r'MQV\s*Vietsub|Nguyễn\s*Tường\s*Vietsub|2K\s*Sub|Tỷ\s*Đệ\s*Muội|Tiểu\s*Sư\s*Muội|'
    r'Thiên\s*Phạt\s*Review|Tiểu\s*Hồ\s*Review(?:\s*\(Dorovietsub\))?|Mễ\s*Lạc\s*Review|ChiuChiuSubTV|'
    r'Thiên\s*Ảnh\s*Studio|Mộng\s*Ảnh\s*Studio|Vân\s*Mộng\s*Studio|Nhật\s*Ảnh\s*Studio|Vạn\s*Ảnh\s*Studio|Mị\s*Ảnh\s*Studio|'
    r'Gia\s*Nhi\s*Review|Phim\s*Zoo\s*AI|Zoo\s*AI\s*phim|Phim\s*Zombie|Akatsuki\s*Review|'
    r'Trùm\s*Phim\s*Sinh\s*Tồn(?:\s*New)?|Sinh\s*Tồn\s*Tận\s*Thế|'
    r'Egg\s*Vietsub|Lara\s*Sub|Bản\s*Tin\s*Cherry|HiCherrySub|'
    r'Bốn\s*Lù\s*Vietsub|Cosii\s*Sub|Best\s*Sub|Coi\s*TV|TusVietsub|Tiểu\s*Hồ\s*Tu\s*Tiên|'
    r'Kon\s*Review|Thỏ\s*Sub(?:\s*[–\-]\s*Phim\s*AI\s*Vietsub)?|KaoKao\s*VIETSUB|Master\s*Review|'
    r'Hoạt\s*Hình\s*(?:Kinh\s*Dị|Tận\s*Thế|3D[^|]*)|Phim\s*Hoạt\s*Hình[^|]*'
    r')|#\w+)\s*["\'.]*\s*$',
    re.IGNORECASE
)

LEAD_TOKEN_RE = re.compile(
    r'^(?:\s*(?:'
    r'All\s+In\s+One|'
    r'Revi?ew\s+Phim|'
    r'Tóm\s+Tắt\s+Phim|'
    r'Tổng\s+Hợp(?:\s+(?:Siêu\s*(?:Hay|Hài)|Full|Trọn\s*Bộ))*|'
    r'Siêu\s*(?:Hay|Hài|Phẩm)(?:\s+(?:Full|Trọn\s*Bộ|Tổng\s*Hợp))*|'
    r'Ful+l(?:\s*(?:Dài(?:\s*\d+(?:[.,]\d+)?\s*(?:H|Giờ|Tiếng)?)?|Video|Bộ|Kết|END|Version(?:\s*\d+(?:\s*[-–+]\s*\d+)*)?))?(?=\s*(?:[\|\-:–,\(\[]|$|\d|Phần|Tập|Mùa|P\d|S\d|SS\d))|'
    r'Trọn\s*Bộ(?:\s*(?:Siêu\s*(?:Hay|Hài)))?|'
    r'Version\s*\d+(?:\s*[-–+]\s*\d+)*|'
    r'\d+(?:[.,]\d+)?\s*(?:H|Giờ|Tiếng)(?:\s*\d+\s*(?:Phút|P)?)?(?:\s*Thỏa\s*Mãn)?|'
    r'(?:Ful+l\s*)?(?:Phần|Tập|Mùa|Bộ|P|S|SS|Version|EP)\s*\d+(?:\s*[-–+~.&]\s*(?:Phần|Tập|Mùa|P|S|SS|EP|Version|Part)?\s*\d+)*(?:\s*END)?(?:\s*Part\s*\d*)?|'
    r'Part\s*\d+|'
    r'\d{1,3}\s*[~–-]\s*\d{2,4}(?:\s*END)?|'
    r'\(\s*(?:Tổng\s*Hợp[^)]*|Trọn\s*Bộ[^)]*|Siêu\s*Hay[^)]*|Siêu\s*Hài[^)]*|FIX|END|Full[^)]*|Tập\s*Cuối|Phim\s*AI|Siêu\s*Phẩm\s*Kinh\s*Dị[^)]*|\d+(?:[.,]\d+)?\s*(?:H|Giờ|Tiếng)[^)]*|(?:EP|Tập|Phần|Mùa|Part|P)?\s*\d+(?:\s*[-–+~.&]\s*(?:P|Part|EP|Tập)?\s*\d+)*)\s*\)'
    r')\s*[\|\-:–,]?\s*)+',
    re.IGNORECASE
)

GENERIC_FILLER_WORDS = {
    'tổng', 'hợp', 'trọn', 'bộ', 'siêu', 'hay', 'hài', 'phẩm', 'full', 'dài',
    'video', 'phim', 'hoạt', 'hình', '3d', 'ai', 'thuyết', 'minh', 'vietsub',
    'review', 'tóm', 'tắt', 'tập', 'phần', 'mùa', 'end', 'kết', 'bản', 'đẹp',
    'hd', '4k', '1080p', 'version', 'fix', 'hot', 'mới', 'nhất', 'cực'
}


def is_generic_title_segment(seg):
    """Return True if a title segment has no real film name beyond generic marketing/episode tokens."""
    if not seg:
        return True
    s = re.sub(r'[│｜¦]', '|', str(seg))
    s = re.sub(r'\b\d+(?:[.,]\d+)?\s*(?:h|giờ|tiếng|phút|p)\b', ' ', s, flags=re.I)
    words = [w for w in re.findall(r'[^\W_]+', s.lower()) if w not in GENERIC_FILLER_WORDS and not w.isdigit()]
    alpha_chars = sum(len(w) for w in words if any(c.isalpha() for c in w))
    return alpha_chars < 4


def clean_core_title(title):
    s = re.sub(r'[│｜¦]', '|', title or "")
    s = re.sub(r'^[\s🔥⚡🎬💥✨🌟⭐📌▶️]+', '', s)

    def _unwrap_bracket(m):
        inner = m.group(1).strip()
        test_inner = LEAD_TOKEN_RE.sub('', inner).strip()
        if not test_inner or is_generic_title_segment(test_inner):
            return " "
        return f" {inner} "

    s = re.sub(r'【([^】]*)】', _unwrap_bracket, s)
    s = re.sub(r'\[([^\]]*)\]', _unwrap_bracket, s)
    s = re.sub(r'《([^》]*)》', r' \1 ', s)

    for _ in range(8):
        new_s = LEAD_TOKEN_RE.sub('', s).strip()
        new_s = re.sub(r'^[\|\-:–,\s"\'🔥⚡🎬💥✨🌟⭐📌▶️]+', '', new_s).strip()
        if new_s == s:
            break
        s = new_s

    for _ in range(5):
        new_s = CHANNEL_SUFFIX_RE.sub('', s).strip()
        new_s = re.sub(r'\s*\((?:Phần|Tập|Mùa|EP|Full|END|Tập\s*Cuối|\d+\s*Tập)\s*\d*[^)]*\)\s*$', '', new_s, flags=re.I).strip()
        new_s = re.sub(
            r'\s+(?:Tập\s+)?(?:Phần|Tập|Mùa|P)\s*\d+(?:\s*[-–~+&]\s*\d+)?(?:\s*Full)?(?:\s*Thuyết\s*Minh.*|\s*Trọn\s*Bộ.*|\s*Full\s*HD.*)?$',
            '',
            new_s,
            flags=re.I
        ).strip()
        new_s = re.sub(r'\s+[\|\-]\s*(?:P|Phần|Mùa)\s*\d+\s*$', '', new_s, flags=re.I).strip()
        new_s = re.sub(r'\s+Thuyết\s*Minh(?:\s*Tiếng\s*Việt)?(?:\s*Trọn\s*Bộ)?(?:\s*Full\s*HD\s*1080P|\s*4K\s*FULL)?.*$', '', new_s, flags=re.I).strip()
        if new_s == s:
            break
        s = new_s

    # If the title still splits on '|' with trailing generic or channel tokens, strip generic leading segments
    if '|' in s:
        segs = [clean_core_title_segment(p) for p in s.split('|')]
        kept = [p for p in segs if p and not CHANNEL_SUFFIX_RE.match(f'| {p}') and not is_generic_title_segment(p)]
        if kept:
            s = ' | '.join(kept)

    s = re.sub(r'^[\|\-:–,\s"\']+|[\|\-:–,\s"\'.]+$', '', s)
    return re.sub(r'\s+', ' ', s).strip()


def clean_core_title_segment(seg):
    s = re.sub(r'^[\|\-:–,\s"\'🔥⚡🎬💥✨🌟⭐📌▶️]+|[\|\-:–,\s"\'.]+$', '', seg or '').strip()
    for _ in range(4):
        ns = LEAD_TOKEN_RE.sub('', s).strip()
        ns = re.sub(r'^[\|\-:–,\s"\']+', '', ns).strip()
        if ns == s:
            break
        s = ns
    return re.sub(r'\s+', ' ', s).strip()


def series_grouping_key(title):
    """Canonical punctuation-agnostic series key for merging episodes within and across channels."""
    ct = clean_core_title(title)
    if '|' in ct:
        for seg in ct.split('|'):
            cand = clean_core_title_segment(seg)
            if len(cand) >= 6 and not is_generic_title_segment(cand) and not CHANNEL_SUFFIX_RE.match(f'| {cand}'):
                ct = cand
                break
    if is_generic_title_segment(ct):
        return ""
    ct_alnum = re.sub(r'[^\w\s]', ' ', ct).lower()
    return re.sub(r'\s+', ' ', ct_alnum).strip()


def hms_to_sec(text):
    """Convert H:MM:SS or M:SS duration string to integer seconds."""
    if not text:
        return 0
    try:
        nums = [int(x) for x in str(text).strip().split(":")]
        if len(nums) == 3:
            return nums[0] * 3600 + nums[1] * 60 + nums[2]
        if len(nums) == 2:
            return nums[0] * 60 + nums[1]
        return nums[0]
    except ValueError:
        return 0


def parse_part_info(text, default_prefix="Phần"):
    """
    Extract normalized episode prefix, range bounds, merge flag, and clean label
    from titles/labels such as 'Phần 1+2', 'Phần 1-3', 'TẬP 793+794', 'Phần 10.1', 'Mùa 5 - P2', '[Full 4]', '[Full-S3]'.
    """
    s = re.sub(r'\(\s*gộp trùng[^)]*\)', '', text or '', flags=re.IGNORECASE)
    s = re.sub(r'[\[\]【】]', ' ', s).strip()

    # Handle season + part combination like 'Mùa 5 - P2'
    m_season_part = re.search(r'\bMùa\s*(\d+)\s*[-–|]\s*(?:Phần|P)\s*(\d+)', s, flags=re.IGNORECASE)
    if m_season_part:
        season_n = int(m_season_part.group(1))
        part_n = int(m_season_part.group(2))
        return {
            "prefix": "Mùa",
            "startNum": part_n,
            "endNum": part_n,
            "seasonNum": season_n,
            "subNum": 0,
            "isMerged": False,
            "label": f"Mùa {season_n} - P{part_n}",
        }

    # Handle decimal/sub-part like 'Phần 10.1'
    m_dec = re.search(r'\b(Phần|Tập|Mùa|P)\s*(\d+)\.(\d+)\b', s, flags=re.IGNORECASE)
    if m_dec:
        raw_kw = m_dec.group(1).lower()
        prefix = "Tập" if raw_kw == "tập" else ("Mùa" if raw_kw == "mùa" else "Phần")
        a = int(m_dec.group(2))
        b = int(m_dec.group(3))
        return {
            "prefix": prefix,
            "startNum": a,
            "endNum": a,
            "seasonNum": 0,
            "subNum": b,
            "isMerged": False,
            "label": f"{prefix} {a}.{b}",
        }

    # Handle single or chained merged episodes: 'Phần 1+2', 'Phần 1+2+3', 'Phần 1-3', 'TẬP 793+794', '[Full 4]', '[Full-S3]', 'FULLSS1', 'FullTập1-185END'
    m_ep = re.search(
        r'(?:\b|(?<=Full))(Phần|Tập|Mùa|P|SS|Full\s*-?\s*SS?|Full(?=\s+\d+\b)|Version)\s*(\d+)((?:\s*[+\-–&]\s*(?:(?:Phần|Tập|Mùa|P|SS)\s*)?\d+)*)',
        s,
        flags=re.IGNORECASE
    )
    if not m_ep:
        return None

    raw_kw = re.sub(r'\s+', '', m_ep.group(1).lower())
    prefix = "Tập" if raw_kw == "tập" else ("Mùa" if raw_kw in ("mùa", "ss", "full-s", "fulls", "fullss", "full-ss") else ("Phần" if raw_kw in ("phần", "p", "full", "version") else default_prefix))
    first_num = int(m_ep.group(2))
    tail = m_ep.group(3) or ""

    # Parse chained numbers and separators
    chain_tokens = re.findall(r'([+\-–&])\s*(?:(?:Phần|Tập|Mùa|P)\s*)?(\d+)', tail, flags=re.IGNORECASE)
    if not chain_tokens:
        return {
            "prefix": prefix,
            "startNum": first_num,
            "endNum": first_num,
            "seasonNum": 0,
            "subNum": 0,
            "isMerged": False,
            "label": f"{prefix} {first_num}",
        }

    nums = [first_num] + [int(n) for _, n in chain_tokens]
    # Sub-part shorthand like 'Phần 10 - 1' where second number < first number
    if len(chain_tokens) == 1 and chain_tokens[0][0] in ("-", "–") and nums[1] < first_num:
        return {
            "prefix": prefix,
            "startNum": first_num,
            "endNum": first_num,
            "seasonNum": 0,
            "subNum": nums[1],
            "isMerged": False,
            "label": f"{prefix} {first_num}.{nums[1]}",
        }

    # Valid merged range only when sequence progresses upwards (e.g. 1+2, 1-3, 793+794)
    if nums[-1] > first_num:
        formatted_tail = "".join(
            f"{'-' if sep == '–' else sep}{num}"
            for sep, num in chain_tokens
        )
        return {
            "prefix": prefix,
            "startNum": first_num,
            "endNum": nums[-1],
            "seasonNum": 0,
            "subNum": 0,
            "isMerged": True,
            "label": f"{prefix} {first_num}{formatted_tail}",
        }

    return {
        "prefix": prefix,
        "startNum": first_num,
        "endNum": first_num,
        "seasonNum": 0,
        "subNum": 0,
        "isMerged": False,
        "label": f"{prefix} {first_num}",
    }


def parse_part_number(title):
    info = parse_part_info(title)
    return info["endNum"] if info else None


def normalize_part_label(part):
    """Ensure merged range labels are preserved cleanly while keeping redundancy notes."""
    raw_lbl = part.get("label") or ""
    note_match = re.search(r'(\s*\[[^\]]+\]\s*)$', raw_lbl)
    note_suffix = note_match.group(1) if note_match else ""
    clean_lbl = raw_lbl[:note_match.start()].strip() if note_match else raw_lbl.strip()

    lbl_info = parse_part_info(clean_lbl)
    ttl_info = parse_part_info(part.get("title") or "")

    # Prefer title's merged range if label dropped '+2' / '-3' etc., or if label lost Tập/Mùa prefix
    chosen = lbl_info
    if ttl_info:
        if not lbl_info:
            chosen = ttl_info
        elif ttl_info["isMerged"] and not lbl_info["isMerged"] and ttl_info["startNum"] == lbl_info["startNum"]:
            chosen = ttl_info
        elif ttl_info["isMerged"] and not lbl_info["isMerged"] and lbl_info["prefix"] == "Phần" and ttl_info["prefix"] in ("Tập", "Mùa"):
            chosen = ttl_info

    if chosen:
        return f"{chosen['label']}{note_suffix}", chosen
    return raw_lbl or f"Phần {part.get('index', 1)}", None


def part_sort_key(part, fallback_pos=0):
    """Sort parts monotonically: standalone episodes in order, merged compilations right after their end episode."""
    clean_lbl = re.sub(r'\s*\[[^\]]+\]\s*$', '', part.get("label") or "").strip()
    info = parse_part_info(clean_lbl) or parse_part_info(part.get("title") or "")
    pub_dt = parse_iso_utc(part.get("publishedAt")) or datetime.min.replace(tzinfo=timezone.utc)
    if info:
        return (
            info.get("seasonNum", 0),
            info["endNum"],
            1 if info["isMerged"] else 0,
            info["startNum"],
            info.get("subNum", 0),
            fallback_pos,
            pub_dt,
        )
    return (0, part.get("index", fallback_pos + 1), 0, part.get("index", fallback_pos + 1), 0, fallback_pos, pub_dt)


def fetch_channel_browse_data(channel_id, fetch_all_pages=True):
    """
    Fetch video durations and metadata via YouTube Innertube browse API.
    When fetch_all_pages=True, follows continuationCommand tokens until the entire channel
    uploads playlist (VLUU...) is exhausted, with no artificial 100- or 400-video cap.
    """
    dur_map = {}
    videos_list = []
    if not channel_id or not channel_id.startswith("UC"):
        return dur_map, videos_list
    uploads_playlist_id = f"VLUU{channel_id[2:]}"
    seen_vids = set()
    now_utc = datetime.now(timezone.utc)
    continuation = None
    page = 0

    while True:
        try:
            body = {
                "context": {
                    "client": {
                        "clientName": "WEB",
                        "clientVersion": "2.20241111.01.00",
                        "hl": "vi",
                        "gl": "VN"
                    }
                }
            }
            if page == 0:
                body["browseId"] = uploads_playlist_id
            else:
                if not continuation:
                    break
                body["continuation"] = continuation

            req = urllib.request.Request(
                "https://www.youtube.com/youtubei/v1/browse?prettyPrint=false",
                data=json.dumps(body).encode("utf-8"),
                headers={
                    "Content-Type": "application/json",
                    "User-Agent": HEADERS["User-Agent"]
                },
                method="POST"
            )
            txt = urllib.request.urlopen(req, timeout=15).read().decode("utf-8", errors="ignore")
            for d_str, vid in re.findall(
                r'"thumbnailBadgeViewModel":\{"text":"([0-9:]+)"[^}]*"animationActivationTargetId":"([^"]+)"',
                txt
            ):
                sec = hms_to_sec(d_str)
                if sec > 0 and vid not in dur_map:
                    dur_map[vid] = sec
            for vid, sec_str in re.findall(
                r'"playlistVideoRenderer":\{"videoId":"([a-zA-Z0-9_-]{11})"[\s\S]{0,2000}?"lengthSeconds":"(\d+)"',
                txt
            ):
                sec = int(sec_str)
                if sec > 0 and vid not in dur_map:
                    dur_map[vid] = sec

            page_added = 0
            for chunk in txt.split('{"lockupViewModel":')[1:]:
                m_vid = (
                    re.search(r'"animationActivationTargetId":"([a-zA-Z0-9_-]{11})"', chunk)
                    or re.search(r'/vi/([a-zA-Z0-9_-]{11})/', chunk)
                    or re.search(r'"videoId":"([a-zA-Z0-9_-]{11})"', chunk)
                )
                if not m_vid:
                    continue
                vid = m_vid.group(1)
                if vid in seen_vids:
                    continue
                seen_vids.add(vid)

                m_title = re.search(r'"lockupMetadataViewModel":\{"title":\{"content":"((?:[^"\\]|\\.)*)"', chunk)
                if not m_title:
                    continue
                try:
                    title = json.loads(f'"{m_title.group(1)}"')
                except Exception:
                    title = m_title.group(1)

                views = 0
                pub_iso = None
                m_meta = re.search(r'"metadataParts":\[\{"text":\{"content":"([^"]*(?:view|watching|lượt xem|đang xem)[^"]*)"\}[^\]]*?\}[^\]]*\]', chunk, re.I)
                if m_meta:
                    views = parse_compact_number(m_meta.group(1))
                for rel_m in re.findall(r'"text":\{"content":"([^"]+(?:ago|trước))"\}', chunk, re.I):
                    parsed_iso = parse_en_date_to_iso(rel_m, ref_now=now_utc)
                    if parsed_iso:
                        pub_iso = parsed_iso
                        break

                videos_list.append({
                    "videoId": vid,
                    "title": title,
                    "published": pub_iso,
                    "publishedIsApprox": bool(pub_iso),
                    "description": "",
                    "thumbnail": f"https://i.ytimg.com/vi/{vid}/hqdefault.jpg",
                    "durationSec": dur_map.get(vid, 0),
                    "views": views
                })
                page_added += 1

            if not fetch_all_pages:
                break
            tokens = re.findall(r'"continuationCommand":\{"token":"([^"]+)"', txt)
            next_token = tokens[-1] if tokens else None
            if page_added == 0 or not next_token or next_token == continuation:
                break
            continuation = next_token
            page += 1
        except Exception as e:
            print(f"  [Warning] Innertube browse failed for {channel_id} (page {page}): {e}")
            break
    return dur_map, videos_list


def fetch_channel_durations_browse(channel_id):
    dur_map, _ = fetch_channel_browse_data(channel_id)
    return dur_map


def parse_compact_number(text):
    """Parse counts like '159,879 views', '8,3 N lượt xem', '1.9K', '2.4M', '62' into integer."""
    if text is None:
        return 0
    if isinstance(text, (int, float)):
        return int(text)
    s = str(text).replace("\xa0", " ").strip()
    if not s:
        return 0
    s_clean = re.sub(r'\s*(?:views?|likes?|người xem|lượt xem|lượt thích)\b', '', s, flags=re.I).strip()
    m_abbr = re.match(r'^([0-9]+(?:[.,][0-9]+)?)\s*(Tr|K|M|B|N)$', s_clean, flags=re.I)
    if m_abbr:
        val = float(m_abbr.group(1).replace(',', '.'))
        unit = m_abbr.group(2).lower()
        mult = {'k': 1_000, 'n': 1_000, 'm': 1_000_000, 'tr': 1_000_000, 'b': 1_000_000_000}[unit]
        return int(round(val * mult))
    digits = re.sub(r'[^\d]', '', s_clean)
    return int(digits) if digits else 0


def parse_iso8601_duration(dur_str):
    """Parse YouTube API v3 PT#H#M#S duration into integer seconds."""
    if not dur_str:
        return 0
    m = re.match(r'^PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?$', dur_str.strip())
    if not m:
        return 0
    h = int(m.group(1) or 0)
    mn = int(m.group(2) or 0)
    s = int(m.group(3) or 0)
    return h * 3600 + mn * 60 + s


def parse_en_date_to_iso(text, ref_now=None):
    """Parse YouTube dates ('Nov 14, 2026', '2 hours ago', '15 giờ trước') into UTC ISO-8601."""
    if not text:
        return None
    s = str(text).strip()
    now_utc = ref_now or datetime.now(timezone.utc)
    m_abs = re.search(r'([A-Z][a-z]{2}\s+\d{1,2},\s+\d{4})', s)
    if m_abs:
        try:
            dt = datetime.strptime(m_abs.group(1), "%b %d, %Y").replace(tzinfo=timezone.utc)
            return dt.isoformat()
        except ValueError:
            pass
    m_rel_en = re.search(r'(\d+)\s+(second|minute|hour|day|week|month|year)s?\s+ago', s, re.I)
    if m_rel_en:
        qty = int(m_rel_en.group(1))
        unit = m_rel_en.group(2).lower()
        sec_map = {
            "second": 1, "minute": 60, "hour": 3600,
            "day": 86400, "week": 7 * 86400, "month": 30 * 86400, "year": 365 * 86400,
        }
        return (now_utc - timedelta(seconds=qty * sec_map[unit])).isoformat()
    m_rel_vi = re.search(r'(\d+)\s+(giây|phút|giờ|ngày|tuần|tháng|năm)\s+trước', s, re.I)
    if m_rel_vi:
        qty = int(m_rel_vi.group(1))
        unit = m_rel_vi.group(2).lower()
        sec_map_vi = {
            "giây": 1, "phút": 60, "giờ": 3600,
            "ngày": 86400, "tuần": 7 * 86400, "tháng": 30 * 86400, "năm": 365 * 86400,
        }
        return (now_utc - timedelta(seconds=qty * sec_map_vi[unit])).isoformat()
    return None


def fetch_all_channel_durations(max_workers=8):
    """Concurrently collect recent video duration map and browse items across all 8 partner channels."""
    all_durations = {}
    channel_videos_map = {}
    with ThreadPoolExecutor(max_workers=max_workers) as pool:
        futs = {pool.submit(fetch_channel_browse_data, ch["channel_id"]): ch["channel_id"] for ch in CHANNELS}
        for fut in as_completed(futs):
            cid = futs[fut]
            try:
                dur_map, vids = fut.result()
                channel_videos_map[cid] = vids
                for vid, sec in dur_map.items():
                    if sec > 0 and vid not in all_durations:
                        all_durations[vid] = sec
            except Exception:
                channel_videos_map[cid] = []
    return all_durations, channel_videos_map


def fetch_video_stats_next(video_id):
    """Fetch exact views, likes, and publishDate for a video via zero-key Innertube /youtubei/v1/next."""
    try:
        payload = json.dumps({
            "videoId": video_id,
            "context": {
                "client": {
                    "clientName": "WEB",
                    "clientVersion": "2.20241111.01.00",
                    "hl": "en",
                    "gl": "US"
                }
            }
        }).encode("utf-8")
        req = urllib.request.Request(
            "https://www.youtube.com/youtubei/v1/next?prettyPrint=false",
            data=payload,
            headers={
                "Content-Type": "application/json",
                "User-Agent": HEADERS["User-Agent"]
            },
            method="POST"
        )
        txt = urllib.request.urlopen(req, timeout=10).read().decode("utf-8", errors="ignore")

        views = None
        m_v = re.search(r'"videoViewCountRenderer":\{"viewCount":\{"simpleText":"([^"]+)"', txt)
        if not m_v:
            m_v = re.search(r'"factoidRenderer":\{"value":\{"simpleText":"([^"]+)"\},"label":\{"simpleText":"Views"\}', txt)
        if m_v:
            views = parse_compact_number(m_v.group(1))

        likes = None
        m_l_acc = re.search(r'"accessibilityText":"[^"]*like this video along with ([0-9,]+) other', txt, re.I)
        if m_l_acc:
            likes = parse_compact_number(m_l_acc.group(1))
        else:
            m_l_fac = re.search(r'"factoidRenderer":\{"value":\{"simpleText":"([^"]+)"\},"label":\{"simpleText":"Likes"\}', txt)
            if m_l_fac:
                likes = parse_compact_number(m_l_fac.group(1))
            else:
                m_l_btn = re.search(r'"iconName":"LIKE","title":"([0-9.,KMBkmb]+)"', txt)
                if m_l_btn:
                    likes = parse_compact_number(m_l_btn.group(1))

        pub_iso = None
        m_d = re.search(r'"dateText":\{"simpleText":"([^"]+)"\}', txt)
        if m_d:
            pub_iso = parse_en_date_to_iso(m_d.group(1))

        desc = ""
        m_desc = re.search(r'"attributedDescriptionBodyText":\{"content":"((?:[^"\\]|\\.)*)"', txt)
        if m_desc:
            try:
                desc = json.loads(f'"{m_desc.group(1)}"')
            except Exception:
                desc = m_desc.group(1)

        return {"views": views, "likes": likes, "publishDate": pub_iso, "description": desc}
    except Exception:
        return {"views": None, "likes": None, "publishDate": None, "description": ""}


def fetch_vn_title_and_desc_next(video_id):
    """Fetch original Vietnamese title and cleaned synopsis from YouTube Innertube /next (hl=vi)."""
    try:
        payload = json.dumps({
            "videoId": video_id,
            "context": {
                "client": {
                    "clientName": "WEB",
                    "clientVersion": "2.20241111.01.00",
                    "hl": "vi",
                    "gl": "VN"
                }
            }
        }).encode("utf-8")
        req = urllib.request.Request(
            "https://www.youtube.com/youtubei/v1/next?prettyPrint=false",
            data=payload,
            headers={"Content-Type": "application/json", "User-Agent": HEADERS["User-Agent"]},
            method="POST"
        )
        txt = urllib.request.urlopen(req, timeout=10).read().decode("utf-8", errors="ignore")
        title = None
        m_ttl = re.search(r'"videoPrimaryInfoRenderer":\{"title":\{"runs":\[\{"text":"((?:[^"\\]|\\.)*)"', txt)
        if m_ttl:
            try:
                title = json.loads(f'"{m_ttl.group(1)}"')
            except Exception:
                title = m_ttl.group(1)
        desc = ""
        m_desc = re.search(r'"attributedDescriptionBodyText":\{"content":"((?:[^"\\]|\\.)*)"', txt)
        if m_desc:
            try:
                desc = json.loads(f'"{m_desc.group(1)}"')
            except Exception:
                desc = m_desc.group(1)
        return {"title": title, "description": desc}
    except Exception:
        return {"title": None, "description": ""}


def batch_fetch_youtube_api_v3(video_ids, api_key):
    """Fetch exact viewCount, likeCount, durationSec, publishDate in batches of 50 via YouTube Data API v3."""
    results = {}
    if not api_key or not video_ids:
        return results
    unique_ids = list(dict.fromkeys(vid for vid in video_ids if vid))
    for i in range(0, len(unique_ids), 50):
        chunk = unique_ids[i:i + 50]
        ids_param = ",".join(chunk)
        url = (
            f"https://www.googleapis.com/youtube/v3/videos"
            f"?part=statistics,contentDetails,snippet&id={ids_param}&key={api_key}"
        )
        try:
            req = urllib.request.Request(url, headers={"User-Agent": HEADERS["User-Agent"]})
            payload = json.loads(urllib.request.urlopen(req, timeout=15).read().decode("utf-8"))
            for item in payload.get("items", []):
                vid = item.get("id")
                stats = item.get("statistics", {})
                cdet = item.get("contentDetails", {})
                snip = item.get("snippet", {})
                views = int(stats["viewCount"]) if "viewCount" in stats else None
                likes = int(stats["likeCount"]) if "likeCount" in stats else None
                dur_sec = parse_iso8601_duration(cdet.get("duration", ""))
                pub_at = snip.get("publishedAt")
                results[vid] = {
                    "views": views,
                    "likes": likes,
                    "durationSec": dur_sec if dur_sec > 0 else None,
                    "publishDate": pub_at
                }
        except Exception as e:
            print(f"  [Warning] YouTube Data API v3 batch failed (chunk {i}): {e}")
    return results


def batch_fetch_stats(video_ids, max_workers=24):
    """Fetch views, likes, and publishDate using YOUTUBE_API_KEY first, then zero-key Innertube /next fallback."""
    unique_ids = list(dict.fromkeys(vid for vid in video_ids if vid))
    results = {}
    api_key = os.environ.get("YOUTUBE_API_KEY", "").strip()
    if api_key:
        print(f"[Stats] Fetching {len(unique_ids)} videos via YouTube Data API v3...")
        results.update(batch_fetch_youtube_api_v3(unique_ids, api_key))

    remaining = [vid for vid in unique_ids if vid not in results or results[vid].get("views") is None]
    if remaining:
        print(f"[Stats] Fetching {len(remaining)} videos via Innertube /youtubei/v1/next (workers={max_workers})...")
        done_count = 0
        with ThreadPoolExecutor(max_workers=max_workers) as pool:
            futs = {pool.submit(fetch_video_stats_next, vid): vid for vid in remaining}
            for fut in as_completed(futs):
                vid = futs[fut]
                done_count += 1
                try:
                    st = fut.result()
                    if vid in results:
                        for k, v in st.items():
                            if results[vid].get(k) is None and v is not None:
                                results[vid][k] = v
                    else:
                        results[vid] = st
                except Exception:
                    if vid not in results:
                        results[vid] = {"views": None, "likes": None, "publishDate": None}
                if done_count % 500 == 0:
                    print(f"  [Stats Progress] {done_count}/{len(remaining)}...")
    return results


def fetch_video_metadata(video_id):
    """Fetch real lengthSeconds and publishDate directly from YouTube watch page (local/fallback)."""
    url = f"https://www.youtube.com/watch?v={video_id}"
    try:
        req = urllib.request.Request(url, headers=HEADERS)
        html = urllib.request.urlopen(req, timeout=10).read().decode('utf-8', errors='ignore')
        m_len = re.search(r'"lengthSeconds":"(\d+)"', html)
        m_approx = re.search(r'"approxDurationMs":"(\d+)"', html) if not m_len else None
        m_pub = re.search(r'"publishDate":"([^"]+)"', html) or re.search(r'"uploadDate":"([^"]+)"', html)
        duration_sec = int(m_len.group(1)) if m_len else (round(int(m_approx.group(1)) / 1000) if m_approx else None)
        publish_iso = None
        if m_pub:
            dt = parse_iso_utc(m_pub.group(1))
            if dt:
                publish_iso = dt.isoformat()
        return {"durationSec": duration_sec, "publishDate": publish_iso}
    except Exception as e:
        print(f"  [Warning] Metadata fetch failed for {video_id}: {e}")
        return {"durationSec": None, "publishDate": None}


def batch_fetch_metadata(video_ids, known_durations=None, max_workers=10):
    """Fetch real durations & publish dates for a batch of video IDs concurrently."""
    known_durations = known_durations or {}
    unique_ids = list(dict.fromkeys(vid for vid in video_ids if vid))
    results = {}
    missing_ids = []
    for vid in unique_ids:
        if vid in known_durations and known_durations[vid] > 0:
            results[vid] = {"durationSec": known_durations[vid], "publishDate": None}
        else:
            missing_ids.append(vid)

    if not missing_ids:
        return results
    with ThreadPoolExecutor(max_workers=max_workers) as pool:
        future_map = {pool.submit(fetch_video_metadata, vid): vid for vid in missing_ids}
        for fut in as_completed(future_map):
            vid = future_map[fut]
            try:
                results[vid] = fut.result()
            except Exception:
                results[vid] = {"durationSec": None, "publishDate": None}
    return results


def fetch_channel_videos(channel_id, browse_fallback_videos=None):
    url = f"https://www.youtube.com/feeds/videos.xml?channel_id={channel_id}"
    try:
        req = urllib.request.Request(url, headers=HEADERS)
        xml_data = urllib.request.urlopen(req, timeout=15).read()
        root = ET.fromstring(xml_data)
        ns = {
            'atom': 'http://www.w3.org/2005/Atom',
            'yt': 'http://www.youtube.com/xml/schemas/2015',
            'media': 'http://search.yahoo.com/mrss/'
        }
        videos = []
        for entry in root.findall('atom:entry', ns):
            vid_elem = entry.find('yt:videoId', ns)
            title_elem = entry.find('atom:title', ns)
            pub_elem = entry.find('atom:published', ns)
            if vid_elem is None or title_elem is None:
                continue

            vid = vid_elem.text.strip()
            title = title_elem.text.strip()
            published = pub_elem.text.strip() if pub_elem is not None else datetime.now(timezone.utc).isoformat()

            desc = ""
            thumb = f"https://i.ytimg.com/vi/{vid}/hqdefault.jpg"
            mg = entry.find('media:group', ns)
            if mg is not None:
                d = mg.find('media:description', ns)
                if d is not None and d.text:
                    desc = d.text.strip()
                t = mg.find('media:thumbnail', ns)
                if t is not None and 'url' in t.attrib:
                    thumb = t.attrib['url']

            videos.append({
                "videoId": vid,
                "title": title,
                "published": published,
                "description": desc,
                "thumbnail": thumb
            })
        if videos:
            # Sort chronologically (oldest -> newest) so parts & updatedAt never overwrite backwards
            videos.sort(key=lambda v: parse_iso_utc(v["published"]) or datetime.min.replace(tzinfo=timezone.utc))
            return videos
    except Exception as e:
        print(f"  [Warning] RSS failed for {channel_id} ({e}); trying browse fallback...")

    if browse_fallback_videos:
        # Take newest 15 from Innertube browse and sort oldest -> newest for chronological ingestion
        fallback = list(browse_fallback_videos[:15])
        fallback.sort(key=lambda v: parse_iso_utc(v.get("published")) or datetime.min.replace(tzinfo=timezone.utc))
        return fallback
    return []


def recalculate_film_summary(film):
    """Recalculate parts labels, monotonic order, unique index (1..N), duration summary, and updatedAt."""
    parts = film.get("parts", [])
    if not parts:
        return

    # Normalize labels so merged ranges (e.g. 1+2, 793+794) are never truncated
    for p in parts:
        clean_lbl, _ = normalize_part_label(p)
        if clean_lbl:
            p["label"] = clean_lbl

    indexed_parts = list(enumerate(parts))
    indexed_parts.sort(key=lambda item: part_sort_key(item[1], fallback_pos=item[0]))
    sorted_parts = [item[1] for item in indexed_parts]

    for idx, p in enumerate(sorted_parts, start=1):
        p["index"] = idx

    film["parts"] = sorted_parts
    film["totalParts"] = len(sorted_parts)
    film["partsStr"] = f"{len(sorted_parts)} phần" if len(sorted_parts) > 1 else "1 phần (Phần 1)"

    total_sec = sum(p.get("duration", 0) for p in sorted_parts if not p.get("isRedundant") and p.get("duration"))
    if total_sec > 0:
        film["totalDurationSec"] = total_sec
        film["totalDurationStr"] = format_total_duration_vi(total_sec)

    active_parts = [p for p in sorted_parts if not p.get("isRedundant")] or sorted_parts
    total_views = sum(int(p.get("views") or 0) for p in active_parts)
    total_likes = sum(int(p.get("likes") or 0) for p in active_parts)
    if total_views > 0 or any("views" in p for p in active_parts):
        film["totalViews"] = total_views
    if total_likes > 0 or any("likes" in p for p in active_parts):
        film["totalLikes"] = total_likes

    # Keep chronologically earliest publishedAt (if missing) and newest updatedAt across film + parts
    oldest_ts = film.get("publishedAt")
    newest_ts = film.get("updatedAt") or film.get("publishedAt")
    for p in sorted_parts:
        p_pub = p.get("publishedAt")
        if p_pub:
            dt_p = parse_iso_utc(p_pub)
            dt_old = parse_iso_utc(oldest_ts)
            if dt_p and (not dt_old or dt_p < dt_old):
                oldest_ts = p_pub
            newest_ts = max_iso_date(newest_ts, p_pub)
    if oldest_ts and not film.get("publishedAt"):
        film["publishedAt"] = oldest_ts
    if newest_ts:
        film["updatedAt"] = newest_ts
        dt = parse_iso_utc(newest_ts)
        film["isRecent24h"] = bool(dt and (datetime.now(timezone.utc) - dt).total_seconds() <= 86400)


def bump_html_cache_version(base_dir):
    """Update ?v=... cache buster query strings in index.html when data.js changes."""
    index_path = os.path.join(base_dir, "index.html")
    if not os.path.exists(index_path):
        return
    with open(index_path, "r", encoding="utf-8") as f:
        html = f.read()

    ver = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    updated = re.sub(r'(src="(?:data|app)\.js)(?:\?v=[^"]*)?(")', rf'\1?v={ver}\2', html)
    updated = re.sub(r'(href="style\.css)(?:\?v=[^"]*)?(")', rf'\1?v={ver}\2', updated)
    if updated != html:
        with open(index_path, "w", encoding="utf-8") as f:
            f.write(updated)
        print(f"[Auto-Update] Bumped asset cache version in index.html to v={ver}.")


def needs_duration_repair(part):
    """Check if a part has a placeholder 7200s ('2:00:00') or missing/zero duration."""
    dur = part.get("duration") or 0
    dur_str = part.get("durationStr") or ""
    if dur <= 0 or "Đang cập nhật" in dur_str:
        return True
    if dur == 7200 and dur_str == "2:00:00":
        return True
    return False


def repair_existing_catalog(films, browse_durations=None, fetch_watch_fallback=False, repair_parts=False):
    """
    Self-heal missing/placeholder durations (from browse_durations + optional watch fallback)
    and optionally normalize duplicate/misordered merged part indices & labels.
    """
    browse_durations = browse_durations or {}
    to_fetch = []
    for f in films:
        for p in f.get("parts", []):
            if needs_duration_repair(p):
                vid = p.get("id") or p.get("videoId")
                if vid and (vid in browse_durations or fetch_watch_fallback):
                    to_fetch.append(vid)

    meta_map = {}
    if to_fetch:
        unique_count = len(set(to_fetch))
        print(f"[Repair] Resolving real durations for {unique_count} missing/placeholder videos (fetch_watch_fallback={fetch_watch_fallback})...")
        if fetch_watch_fallback:
            meta_map = batch_fetch_metadata(to_fetch, known_durations=browse_durations, max_workers=10)
        else:
            meta_map = {vid: {"durationSec": browse_durations[vid], "publishDate": None} for vid in set(to_fetch) if vid in browse_durations}

    repaired_films = 0
    for f in films:
        changed = False
        parts = f.get("parts", [])
        for p in parts:
            vid = p.get("id") or p.get("videoId")
            if vid in meta_map and needs_duration_repair(p):
                info = meta_map[vid]
                if info.get("durationSec") and info["durationSec"] > 0:
                    p["duration"] = info["durationSec"]
                    p["durationStr"] = format_part_duration_hms(info["durationSec"])
                    changed = True
                if info.get("publishDate") and not p.get("publishedAt"):
                    p["publishedAt"] = info["publishDate"]
                    changed = True

        # Always auto-repair films with duplicate part.index or stale "Đang cập nhật" when total > 0
        idxs = [p.get("index") for p in parts]
        has_dup_idx = len(set(idxs)) != len(idxs)
        has_missing_total = ("Đang cập nhật" in (f.get("totalDurationStr") or "")) and any((p.get("duration") or 0) > 0 for p in parts)

        if repair_parts:
            before_snapshot = [(p.get("index"), p.get("label"), p.get("id")) for p in parts]
            recalculate_film_summary(f)
            after_snapshot = [(p.get("index"), p.get("label"), p.get("id")) for p in f.get("parts", [])]
            if after_snapshot != before_snapshot:
                changed = True
        elif changed or has_dup_idx or has_missing_total:
            recalculate_film_summary(f)
            changed = True

        if changed:
            repaired_films += 1

    if repaired_films > 0:
        print(f"[Repair] Repaired durations and/or part numbering on {repaired_films} films.")
    return repaired_films


def backfill_catalog_stats(films, refresh_all=False, max_recent=150):
    """Populate/refresh views, likes, durationSec, and publishDate on existing catalog films."""
    target_vids = []
    if refresh_all:
        for f in films:
            for p in f.get("parts", []):
                vid = p.get("id") or p.get("videoId")
                if vid:
                    target_vids.append(vid)
    else:
        api_key = os.environ.get("YOUTUBE_API_KEY", "").strip()
        # Always fill missing stats; if API key is present, also refresh top max_recent recent films
        sorted_recent_ids = set()
        if api_key:
            ranked = sorted(
                films,
                key=lambda x: parse_iso_utc(x.get("updatedAt") or x.get("publishedAt")) or datetime.min.replace(tzinfo=timezone.utc),
                reverse=True
            )
            sorted_recent_ids = {f.get("id") for f in ranked[:max_recent]}
        for f in films:
            if not is_valid_3d_film_video(f.get("title", ""), f.get("totalDurationSec") or 0, f.get("channelId", ""), f.get("publishedAt") or ""):
                continue
            is_recent_refresh = f.get("id") in sorted_recent_ids
            for p in f.get("parts", []):
                vid = p.get("id") or p.get("videoId")
                if vid and (is_recent_refresh or p.get("views") is None or p.get("views") == 0 or p.get("likes") is None or not p.get("publishedAt") or needs_duration_repair(p)):
                    target_vids.append(vid)

    unique_targets = list(dict.fromkeys(target_vids))
    if not unique_targets:
        return 0

    stats_map = batch_fetch_stats(unique_targets, max_workers=24)
    updated_films = 0
    for f in films:
        changed = False
        for p in f.get("parts", []):
            vid = p.get("id") or p.get("videoId")
            st = stats_map.get(vid)
            if not st:
                continue
            if st.get("views") is not None and p.get("views") != st["views"]:
                p["views"] = st["views"]
                changed = True
            if st.get("likes") is not None and p.get("likes") != st["likes"]:
                p["likes"] = st["likes"]
                changed = True
            if st.get("durationSec") and st["durationSec"] > 0 and needs_duration_repair(p):
                p["duration"] = st["durationSec"]
                p["durationStr"] = format_part_duration_hms(st["durationSec"])
                changed = True
            if st.get("publishDate") and not p.get("publishedAt"):
                p["publishedAt"] = st["publishDate"]
                changed = True
        if changed:
            recalculate_film_summary(f)
            updated_films += 1

    if updated_films > 0:
        print(f"[Stats] Updated views/likes/dates on {updated_films} films.")
    return updated_films


def check_video_oembed_alive(video_id):
    """Return False if YouTube oEmbed definitively returns 401/403/404/410 (deleted/private/blocked embed)."""
    url = f"https://www.youtube.com/oembed?url=https://www.youtube.com/watch?v={video_id}&format=json"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": HEADERS["User-Agent"]})
        with urllib.request.urlopen(req, timeout=8) as resp:
            return resp.status == 200
    except urllib.error.HTTPError as e:
        if e.code in (400, 401, 403, 404, 410):
            return False
        return True
    except Exception:
        return True


def prune_dead_videos(films, max_workers=16):
    """Check oEmbed availability for suspect (missing date / 0 views / 0 duration) videos and prune dead entries."""
    suspect_vids = set()
    for f in films:
        film_no_date = not (f.get("updatedAt") or f.get("publishedAt"))
        film_zero_views = (f.get("totalViews") or 0) == 0
        for p in f.get("parts", []):
            vid = p.get("id") or p.get("videoId")
            if not vid:
                continue
            if film_no_date or film_zero_views or not p.get("publishedAt") or (p.get("views") or 0) == 0 or (p.get("duration") or 0) == 0:
                suspect_vids.add(vid)

    if not suspect_vids:
        return films, 0

    print(f"[Prune-Dead] Checking oEmbed availability for {len(suspect_vids)} suspect video(s)...")
    dead_vids = set()
    with ThreadPoolExecutor(max_workers=max_workers) as pool:
        futs = {pool.submit(check_video_oembed_alive, vid): vid for vid in suspect_vids}
        for fut in as_completed(futs):
            vid = futs[fut]
            try:
                if not fut.result():
                    dead_vids.add(vid)
            except Exception:
                pass

    if not dead_vids:
        print("[Prune-Dead] All suspect videos are reachable.")
        return films, 0

    kept_films = []
    pruned_count = 0
    for f in films:
        parts = f.get("parts", [])
        alive_parts = [p for p in parts if (p.get("id") or p.get("videoId")) not in dead_vids]
        if not alive_parts:
            pruned_count += 1
            continue
        if len(alive_parts) != len(parts):
            f["parts"] = alive_parts
            _recompute_film_dates_from_parts(f)
            recalculate_film_summary(f)
            pruned_count += 1
        kept_films.append(f)

    print(f"[Prune-Dead] Pruned {len(dead_vids)} unavailable video(s) affecting {pruned_count} film(s).")
    return kept_films, pruned_count


def clean_and_reclassify_catalog(films, fetch_missing_desc=False):
    """
    Filter catalog strictly to 3D films (removing 2D Manhua Audio series, non-Vietnamese uploads,
    0s / <20m clips, and empty titles), restore film_559, clean plot summaries, and infer canonical genres + subGenres.
    """
    # Step A: Fix film_559 which had 91 2D audio parts ('NGỰ THÚ SƯ MẠNH NHẤT') attached under a 3D Part 1 ('KẺ LÀM MÀU MẠNH NHẤT')
    for f in films:
        if f.get("id") == "film_559":
            kept_parts = [p for p in f.get("parts", []) if (p.get("id") or "") == "Tp6ygCmLXek"]
            if kept_parts:
                f["title"] = "FULL MÙA 1 | KẺ LÀM MÀU MẠNH NHẤT"
                f["parts"] = kept_parts
                recalculate_film_summary(f)

    # Step B: Remove non-3D films and filter out any non-3D / 0s / short parts inside series
    cleaned_films = []
    removed_films = 0
    for f in films:
        ch_id = f.get("channelId", "")
        if ch_id in BANNED_CHANNEL_IDS:
            removed_films += 1
            continue
        valid_parts = []
        for p in f.get("parts", []):
            p_dur = p.get("duration") or 0
            p_title = p.get("title") or ""
            p_pub = p.get("publishedAt") or f.get("publishedAt") or ""
            if p_dur <= 0 or p_dur < 600:
                continue
            if ch_id == "chiuchiusubtv" and str(p_pub).startswith("2025-"):
                continue
            if not VI_DIACRITIC_RE.search(p_title) or NON_3D_TITLE_REGEX.search(p_title):
                continue
            valid_parts.append(p)

        if not valid_parts:
            removed_films += 1
            continue

        f["parts"] = valid_parts
        _recompute_film_dates_from_parts(f)
        recalculate_film_summary(f)
        total_dur = f.get("totalDurationSec") or 0
        film_pub = f.get("publishedAt") or f.get("updatedAt") or ""
        if total_dur < 1200 or not is_valid_3d_film_video(f.get("title", ""), total_dur, channel_id=ch_id, published_at=film_pub):
            removed_films += 1
            continue
        cleaned_films.append(f)

    # Step C: Restore any auto-translated English titles or generic/boilerplate synopses via /next (hl=vi)
    if fetch_missing_desc:
        need_vn_meta = []
        for f in cleaned_films:
            t = f.get("title") or ""
            rev = f.get("review") or ""
            has_en_title = bool(
                re.search(r'\b(episode|while|others rely|beast tamer|raises)\b', t, re.I)
                or (re.search(r'[a-zA-Z]{5,}', t) and not re.search(r'[àáạảãâầấậẩẫăằắặẳẵèéẹẻẽêềếệểễìíịỉĩòóọỏõôồốộổỗơờớợởỡùúụủũưừứựửữỳýỵỷỹđ]', t, re.I))
            )
            has_bad_rev = (
                not rev
                or rev.startswith("Phim hoạt hình mới tuyển chọn")
                or bool(re.search(r'ngân hàng|số tài khoản|ủng hộ kênh|tất cả hình ảnh và âm thanh', rev, re.I))
            )
            if has_en_title or has_bad_rev:
                vid = f["parts"][0].get("id") or f["parts"][0].get("videoId")
                if vid:
                    need_vn_meta.append((f, vid, has_en_title))

        if need_vn_meta:
            print(f"[Clean-3D] Fetching Vietnamese title/synopsis for {len(need_vn_meta)} films...")
            with ThreadPoolExecutor(max_workers=20) as pool:
                fut_map = {pool.submit(fetch_vn_title_and_desc_next, vid): (f, has_en_title) for f, vid, has_en_title in need_vn_meta}
                for fut in as_completed(fut_map):
                    f_obj, fix_title = fut_map[fut]
                    try:
                        res = fut.result()
                        if fix_title and res.get("title"):
                            new_t = re.sub(r'\s*\|\s*chiuchiu\s*subtv\s*$', '', res["title"], flags=re.I).strip()
                            f_obj["title"] = new_t
                        if res.get("description"):
                            cleaned = clean_plot_summary(res["description"], f_obj.get("title", ""), f_obj.get("channelName", ""))
                            if cleaned:
                                f_obj["review"] = cleaned
                    except Exception:
                        pass

    # Step D: Strip boilerplate from all reviews and re-classify canonical 3D genres + subGenres
    reclassified = 0
    for f in cleaned_films:
        rev = f.get("review") or ""
        cleaned_rev = clean_plot_summary(rev, f.get("title", ""), f.get("channelName", ""))
        if cleaned_rev:
            f["review"] = cleaned_rev
        elif not rev or re.search(r'ngân hàng|số tài khoản|tất cả hình ảnh và âm thanh|phim hoạt hình mới tuyển chọn|tpbank|ủng hộ ad|ghé shopee', rev, re.I):
            f["review"] = f"{clean_core_title(f.get('title', ''))} — Tuyển tập hoạt hình 3D đặc sắc từ kênh {f.get('channelName', '')}."

        new_genres = infer_genres(f.get("title", ""), f.get("review", ""))
        new_sub_genres = infer_sub_genres(f.get("title", ""), f.get("review", ""))
        if f.get("genres") != new_genres or f.get("subGenres") != new_sub_genres:
            f["genres"] = new_genres
            f["subGenres"] = new_sub_genres
            reclassified += 1

    print(f"[Clean-3D] Removed {removed_films} 2D/short films ({len(cleaned_films)} 3D films kept). Reclassified {reclassified} films.")
    return cleaned_films, (removed_films + reclassified)


def search_candidate_channels(queries=None):
    """Search YouTube (videos > 20 min) and return {channel_id: {name, url, hits}} for unknown channels."""
    known = {c["channel_id"] for c in CHANNELS}
    found = {}
    for q in (queries or DISCOVERY_QUERIES):
        try:
            payload = json.dumps({
                "context": {"client": {"clientName": "WEB", "clientVersion": "2.20250201.00.00", "hl": "vi", "gl": "VN"}},
                "query": q,
                "params": "EgIYAg=="
            }).encode("utf-8")
            req = urllib.request.Request(
                "https://www.youtube.com/youtubei/v1/search?prettyPrint=false", data=payload,
                headers={"Content-Type": "application/json", "User-Agent": HEADERS["User-Agent"]}, method="POST")
            data = json.loads(urllib.request.urlopen(req, timeout=15).read().decode("utf-8", errors="ignore"))
        except Exception as e:
            print(f"  [Discover] search failed for '{q}': {e}")
            continue

        def walk(o):
            if isinstance(o, dict):
                vr = o.get("videoRenderer")
                if vr:
                    runs = (vr.get("ownerText") or {}).get("runs") or []
                    if runs:
                        ep = runs[0].get("navigationEndpoint", {})
                        cid = ep.get("browseEndpoint", {}).get("browseId", "")
                        url = ep.get("commandMetadata", {}).get("webCommandMetadata", {}).get("url", "")
                        if cid.startswith("UC") and cid not in known:
                            e = found.setdefault(cid, {"name": runs[0].get("text", ""), "url": "https://www.youtube.com" + url, "hits": 0})
                            e["hits"] += 1
                for v in o.values():
                    walk(v)
            elif isinstance(o, list):
                for x in o:
                    walk(x)
        walk(data)
    return found


def score_channel(channel_id, sample=20):
    """3D Channel Quality Gate: share of valid 3D (>=40m) long videos among the latest uploads."""
    _, vids = fetch_channel_browse_data(channel_id)
    vids = vids[:sample]
    if len(vids) < 8:
        return 0.0, len(vids)
    ok = [v for v in vids if v.get("durationSec", 0) >= 2400 and is_valid_3d_film_video(v["title"], v["durationSec"])]
    return len(ok) / len(vids), len(vids)


def discover_channels(min_ratio=0.8):
    """Find new candidate channels, score them and stage passing ones in discovered_channels.json (manual approval)."""
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    out_path = os.path.join(base_dir, "discovered_channels.json")
    candidates = search_candidate_channels()
    staged = []
    for cid, info in sorted(candidates.items(), key=lambda kv: -kv[1]["hits"]):
        ratio, n = score_channel(cid)
        verdict = "PASS" if ratio >= min_ratio else "reject"
        print(f"  [Discover] {info['name']} ({cid}) hits={info['hits']} ratio={ratio:.0%}/{n} -> {verdict}")
        if ratio >= min_ratio:
            staged.append({"name": info["name"], "url": info["url"], "channel_id": cid,
                           "score": round(ratio, 2), "hits": info["hits"]})
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump({"generatedAt": datetime.now(timezone.utc).isoformat(), "channels": staged}, f, ensure_ascii=False, indent=2)
    print(f"[Discover] {len(staged)} channels passed the quality gate -> {out_path}. Add approved ones to CHANNELS.")


def _sig_hash(raw_key):
    return "sig:" + hashlib.sha256(raw_key.encode("utf-8")).hexdigest()[:12]


def _extract_ownership_signatures(text, ch_obj, all_channels, paired_targets=None):
    """Extract deterministic hashed ownership signatures (bank/email/social/cross-channel links) from text."""
    sigs = set()
    if not text:
        return sigs
    low = text.lower()

    for m in re.finditer(
        r'(?:stk|số\s*tài\s*khoản|tài\s*khoản|ngân\s*hàng|bank|vietinbank|vietcombank|vcb|techcombank|mb\s*bank|tpbank|acb|bidv|agribank|vpbank|sacombank|momo|zalopay)[^\n\d]{0,36}(\d[\d\s.-]{6,16}\d)',
        low
    ):
        digits = re.sub(r'\D', '', m.group(1))
        if 8 <= len(digits) <= 16:
            sigs.add(_sig_hash("bank:" + digits))

    for email in re.findall(r'[\w.+-]+@[\w-]+\.[\w.-]{2,}', low):
        email = email.strip(".")
        if email and not email.endswith(("example.com", "youtube.com")):
            sigs.add(_sig_hash("email:" + email))

    for soc in re.findall(r'(?:facebook\.com|fb\.com|tiktok\.com|t\.me|zalo\.me|coigiday\.xyz)/[^\s\n"\'<>,]+', low):
        soc = soc.rstrip(".,;:!?/)")
        if soc:
            sigs.add(_sig_hash("social:" + soc))

    # Cross-channel YouTube links / explicit parent-child mentions of another tracked channel
    own_id = ch_obj["id"]
    decoded_text = urllib.request.unquote(low)
    for other in all_channels:
        if other["id"] == own_id:
            continue
        other_cid = other["channel_id"].lower()
        other_handle = urllib.request.unquote(other["url"]).split("/")[-1].lower()
        other_name = other["name"].lower().strip()
        is_sister_mention = (
            len(other_name) >= 6
            and bool(re.search(
                rf'(?:kênh\s*(?:phụ|chính|dự\s*phòng|thứ\s*\d+|số\s*\d+)|hệ\s*thống\s*kênh)[^\n]{{0,48}}{re.escape(other_name)}',
                decoded_text
            ))
        )
        if other_cid in low or (other_handle.startswith("@") and len(other_handle) >= 5 and other_handle in decoded_text) or is_sister_mention:
            pair = tuple(sorted((own_id, other["id"])))
            link_sig = _sig_hash(f"ytlink:{pair[0]}:{pair[1]}")
            sigs.add(link_sig)
            if paired_targets is not None:
                paired_targets.append((other["id"], link_sig))

    return sigs


def _walk_home_linked_channel_ids(obj, own_cid, out_cids):
    """Extract linked UC channel IDs from YouTube Collaborator & Featured Channel links in ytInitialData."""
    if isinstance(obj, dict):
        meta = (obj.get("commandMetadata") or {}).get("webCommandMetadata") or {}
        if meta.get("webPageType") == "WEB_PAGE_TYPE_CHANNEL":
            bid = (obj.get("browseEndpoint") or {}).get("browseId") or ""
            if bid.startswith("UC") and bid != own_cid:
                out_cids.add(bid)
        for v in obj.values():
            _walk_home_linked_channel_ids(v, own_cid, out_cids)
    elif isinstance(obj, list):
        for x in obj:
            _walk_home_linked_channel_ids(x, own_cid, out_cids)


def _fetch_channel_home_signals(channel_id):
    """Fetch channel description + official YouTube Home Collaborator/Featured Channel IDs."""
    try:
        req = urllib.request.Request(
            f"https://www.youtube.com/channel/{channel_id}",
            headers={"User-Agent": HEADERS["User-Agent"], "Accept-Language": "vi-VN,vi;q=0.9"}
        )
        html = urllib.request.urlopen(req, timeout=12).read().decode("utf-8", "ignore")
        m = re.search(r'var ytInitialData = (\{.*?\});</script>', html)
        if not m:
            return "", set()
        data = json.loads(m.group(1))
        meta = data.get("metadata", {}).get("channelMetadataRenderer", {})
        desc = meta.get("description", "") or ""
        linked_cids = set()
        _walk_home_linked_channel_ids(data, channel_id, linked_cids)
        return desc, linked_cids
    except Exception:
        return "", set()


def scan_channel_ownership_signatures(channels, films, prev_sigs=None, extra_stats_by_vid=None, force_scan=False):
    """Build hashed ownership signature map per channel, scanning new/missing channels or all on --sync-groups."""
    sigs_by_ch = {k: sorted(set(v)) for k, v in (prev_sigs or {}).items() if isinstance(v, list)}
    ch_by_id = {c["id"]: c for c in channels}
    cid_to_id = {c["channel_id"]: c["id"] for c in channels}

    # Fold any newly fetched video descriptions from the current run
    if extra_stats_by_vid:
        vid_to_ch = {}
        for f in films:
            f_ch = f.get("channelId")
            for p in f.get("parts", []):
                vid = p.get("id") or p.get("videoId")
                if vid:
                    vid_to_ch[vid] = p.get("channelId") or f_ch
        for vid, st in extra_stats_by_vid.items():
            cid = vid_to_ch.get(vid)
            desc = (st or {}).get("description") or ""
            if cid and cid in ch_by_id and desc:
                paired = []
                found = _extract_ownership_signatures(desc, ch_by_id[cid], channels, paired)
                if found:
                    sigs_by_ch[cid] = sorted(set(sigs_by_ch.get(cid, [])) | found)
                for target_id, link_sig in paired:
                    sigs_by_ch[target_id] = sorted(set(sigs_by_ch.get(target_id, [])) | {link_sig})

    to_scan = [c for c in channels if force_scan or not sigs_by_ch.get(c["id"])]
    if not to_scan:
        return sigs_by_ch

    print(f"[Groups] Scanning ownership signatures across {len(to_scan)} channel(s)...")
    home_signals = {}
    with ThreadPoolExecutor(max_workers=10) as ex:
        fut_map = {ex.submit(_fetch_channel_home_signals, c["channel_id"]): c["id"] for c in to_scan}
        for fut in as_completed(fut_map):
            cid = fut_map[fut]
            try:
                home_signals[cid] = fut.result() or ("", set())
            except Exception:
                home_signals[cid] = ("", set())

    # Collect up to 2 sample videoIds per channel to scan descriptions
    sample_vids_by_ch = {c["id"]: [] for c in to_scan}
    for f in films:
        cid = f.get("channelId")
        if cid in sample_vids_by_ch and len(sample_vids_by_ch[cid]) < 2 and f.get("parts"):
            vid = f["parts"][-1].get("id") or f["parts"][-1].get("videoId")
            if vid:
                sample_vids_by_ch[cid].append(vid)

    sample_ids = [vid for vids in sample_vids_by_ch.values() for vid in vids]
    sample_stats = batch_fetch_stats(sample_ids, max_workers=16) if sample_ids else {}

    for c in to_scan:
        cid = c["id"]
        home_desc, home_linked_cids = home_signals.get(cid, ("", set()))
        combined = home_desc + "\n" + "\n".join(
            (sample_stats.get(vid, {}).get("description") or "") for vid in sample_vids_by_ch[cid]
        )
        paired = []
        found = _extract_ownership_signatures(combined, c, channels, paired)
        if found:
            sigs_by_ch[cid] = sorted(set(sigs_by_ch.get(cid, [])) | found)
        for target_id, link_sig in paired:
            sigs_by_ch[target_id] = sorted(set(sigs_by_ch.get(target_id, [])) | {link_sig})

        # Official YouTube Collaborator / Featured Channels links between tracked channels
        for target_uc in home_linked_cids:
            target_id = cid_to_id.get(target_uc)
            if target_id and target_id != cid:
                pair = tuple(sorted((cid, target_id)))
                link_sig = _sig_hash(f"ytlink:{pair[0]}:{pair[1]}")
                sigs_by_ch[cid] = sorted(set(sigs_by_ch.get(cid, [])) | {link_sig})
                sigs_by_ch[target_id] = sorted(set(sigs_by_ch.get(target_id, [])) | {link_sig})

    return sigs_by_ch


def detect_linked_channel_groups(channels, films, sigs_by_ch):
    """Group linked/parent-child channels via Union-Find over shared ownership signatures."""
    counts = {}
    for f in films:
        ch_list = f.get("channelIds") or ([f.get("channelId")] if f.get("channelId") else [])
        for cid in set(ch_list):
            if cid:
                counts[cid] = counts.get(cid, 0) + 1

    parent = {c["id"]: c["id"] for c in channels}

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(a, b):
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[rb] = ra

    sig_owners = {}
    for c in channels:
        cid = c["id"]
        for s in sigs_by_ch.get(cid, []):
            sig_owners.setdefault(s, []).append(cid)

    for s, owners in sig_owners.items():
        if len(owners) > 1:
            base = owners[0]
            for other in owners[1:]:
                union(base, other)

    clusters = {}
    for c in channels:
        clusters.setdefault(find(c["id"]), []).append(c)

    groups = []
    for root_id, members in clusters.items():
        if len(members) <= 1:
            continue
        members_sorted = sorted(members, key=lambda c: counts.get(c["id"], 0), reverse=True)
        primary = members_sorted[0]
        base_name = primary["name"]
        group_name = base_name if base_name.lower().startswith("hệ thống") else f"Hệ Thống {base_name}"
        groups.append({
            "id": f"group_{primary['id']}",
            "name": group_name,
            "primaryId": primary["id"],
            "memberIds": [m["id"] for m in members_sorted],
            "memberNames": [m["name"] for m in members_sorted],
            "countLabel": f"{len(members_sorted)} kênh"
        })

    groups.sort(key=lambda g: sum(counts.get(mid, 0) for mid in g["memberIds"]), reverse=True)
    return groups


def merge_linked_group_films(films, channel_groups):
    """Merge duplicate series across channels belonging to the same linked studio group."""
    if not channel_groups or not films:
        return films, 0

    ch_to_group = {}
    for g in channel_groups:
        for mid in g["memberIds"]:
            ch_to_group[mid] = g["id"]

    by_group_key = {}
    to_remove = set()
    merged_count = 0

    for idx, f in enumerate(films):
        gid = ch_to_group.get(f.get("channelId"))
        if not gid:
            for cid in (f.get("channelIds") or []):
                if cid in ch_to_group:
                    gid = ch_to_group[cid]
                    break
        if not gid:
            continue

        s_key = series_grouping_key(f.get("title", ""))
        if len(s_key) < 6:
            continue

        bucket_key = (gid, s_key)
        if bucket_key not in by_group_key:
            by_group_key[bucket_key] = idx
            continue

        base_idx = by_group_key[bucket_key]
        base_film = films[base_idx]
        if len(f.get("parts", [])) > len(base_film.get("parts", [])):
            # Promote richer film as base
            by_group_key[bucket_key] = idx
            base_film, f_src = f, base_film
            to_remove.add(base_idx)
        else:
            f_src = f
            to_remove.add(idx)

        known_vids = {p.get("id") or p.get("videoId") for p in base_film.get("parts", []) if p.get("id") or p.get("videoId")}
        for p in f_src.get("parts", []):
            vid = p.get("id") or p.get("videoId")
            if vid and vid in known_vids:
                continue
            p_copy = dict(p)
            if not p_copy.get("channelId"):
                p_copy["channelId"] = f_src.get("channelId")
                p_copy["channelName"] = f_src.get("channelName")
            base_film.setdefault("parts", []).append(p_copy)
            if vid:
                known_vids.add(vid)

        ch_ids = list(base_film.get("channelIds") or ([base_film.get("channelId")] if base_film.get("channelId") else []))
        for cid in (f_src.get("channelIds") or [f_src.get("channelId")]):
            if cid and cid not in ch_ids:
                ch_ids.append(cid)
        base_film["channelIds"] = [c for c in ch_ids if c]
        recalculate_film_summary(base_film)
        merged_count += 1

    if to_remove:
        films = [f for i, f in enumerate(films) if i not in to_remove]
    return films, merged_count


def sync_channel_meta(data, films, channel_groups=None, channel_sigs=None):
    """Keep data['channels'], data['channelGroups'], and counts aligned with CHANNELS."""
    counts = {}
    for f in films:
        ch_list = f.get("channelIds") or ([f.get("channelId")] if f.get("channelId") else [])
        for cid in set(ch_list):
            if cid:
                counts[cid] = counts.get(cid, 0) + 1

    groups = channel_groups if channel_groups is not None else data.get("channelGroups", [])
    ch_to_group = {}
    for g in groups:
        for mid in g.get("memberIds", []):
            ch_to_group[mid] = g

    data["channels"] = []
    for c in CHANNELS:
        entry = {"id": c["id"], "name": c["name"], "url": c["url"], "filmCount": counts.get(c["id"], 0)}
        grp = ch_to_group.get(c["id"])
        if grp:
            entry["groupId"] = grp["id"]
            entry["groupName"] = grp["name"]
        data["channels"].append(entry)

    data["channelGroups"] = groups
    if channel_sigs is not None:
        data["channelSignatures"] = channel_sigs

    merged_reduction = sum(max(0, len(g.get("memberIds", [])) - 1) for g in groups)
    stats = data.setdefault("stats", {})
    stats["totalChannels"] = len(CHANNELS)
    stats["totalChannelGroups"] = len(CHANNELS) - merged_reduction


def _is_approx_iso(ts):
    """Browse-derived relative timestamps carry sub-second microseconds from now_utc."""
    return bool(ts and re.search(r'\.\d+', str(ts)))


def _choose_accurate_publish_iso(approx_pub, exact_pub, now_utc):
    """Prefer exact timestamp unless approx is within 24h and exact is midnight-only dateText."""
    if not exact_pub:
        return approx_pub
    if approx_pub:
        dt_approx = parse_iso_utc(approx_pub)
        dt_exact = parse_iso_utc(exact_pub)
        if (
            dt_approx and dt_exact
            and -3600 <= (now_utc - dt_approx).total_seconds() <= 86400
            and str(exact_pub).endswith("T00:00:00+00:00")
            and abs((dt_approx - dt_exact).total_seconds()) <= 129600
        ):
            return approx_pub
    return exact_pub


def resolve_best_publish_iso(v, info, st, now_utc):
    """Pick second-accurate RSS / API / /next publish timestamp for a fresh video."""
    if v.get("published") and not v.get("publishedIsApprox"):
        return v["published"]
    exact_pub = (info or {}).get("publishDate") or (st or {}).get("publishDate")
    return _choose_accurate_publish_iso(v.get("published"), exact_pub, now_utc)


def _recompute_film_dates_from_parts(film):
    """Recompute film publishedAt (earliest) and updatedAt (latest) directly from parts."""
    valid_dates = []
    for p in film.get("parts", []):
        raw = p.get("publishedAt")
        dt = parse_iso_utc(raw) if raw else None
        if dt is not None:
            valid_dates.append((dt, raw))
    if valid_dates:
        valid_dates.sort(key=lambda x: x[0])
        film["publishedAt"] = valid_dates[0][1]
        film["updatedAt"] = valid_dates[-1][1]


def main():
    if "--discover-channels" in sys.argv:
        discover_channels()
        return

    do_backfill = "--backfill" in sys.argv
    do_backfill_stats = "--backfill-stats" in sys.argv
    do_clean_3d = "--clean-3d" in sys.argv
    do_prune_dead = "--prune-dead" in sys.argv
    do_sync_groups = "--sync-groups" in sys.argv
    do_repair_dates = "--repair-dates" in sys.argv
    do_fast = "--fast" in sys.argv
    do_full_scan = "--full-scan" in sys.argv
    do_catalog_only = "--catalog-only" in sys.argv
    catalog_arg_path = None
    for idx, arg in enumerate(sys.argv[1:], start=1):
        if arg == "--catalog-json" and idx + 1 < len(sys.argv):
            catalog_arg_path = sys.argv[idx + 1]
        elif arg.startswith("--catalog-json="):
            catalog_arg_path = arg.split("=", 1)[1]
    do_repair_parts = "--repair-parts" in sys.argv or do_backfill or do_backfill_stats or do_clean_3d
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    data_js_path = os.path.join(base_dir, "data.js")
    catalog_json_path = os.path.join(base_dir, "youtube_films_catalog.json")
    minified_catalog_path = os.path.abspath(catalog_arg_path) if catalog_arg_path else os.path.join(base_dir, "catalog.json")

    print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] Starting YouTube Auto-Update (backfill={do_backfill}, backfill_stats={do_backfill_stats}, clean_3d={do_clean_3d}, prune_dead={do_prune_dead}, sync_groups={do_sync_groups}, repair_dates={do_repair_dates}, repair_parts={do_repair_parts}, catalog_only={do_catalog_only})...")

    use_json_input = bool(catalog_arg_path and os.path.exists(minified_catalog_path)) or (
        not os.path.exists(data_js_path) and os.path.exists(minified_catalog_path)
    )
    if use_json_input:
        with open(minified_catalog_path, "r", encoding="utf-8") as f:
            data = json.load(f)
    else:
        if not os.path.exists(data_js_path):
            print(f"[Error] Neither catalog.json ({minified_catalog_path}) nor data.js ({data_js_path}) found")
            return

        with open(data_js_path, "r", encoding="utf-8") as f:
            js_text = f.read()

        start_idx = js_text.find("{")
        end_idx = js_text.rfind("}")
        if start_idx == -1 or end_idx == -1:
            print("[Error] Could not parse window.FILMS_DATA from data.js")
            return

        data = json.loads(js_text[start_idx:end_idx + 1])
    films = data.get("films", [])
    stats = data.get("stats", {})

    # Pre-fetch duration map and latest upload fallback map across all tracked channels via Innertube browse
    browse_durations, browse_videos_map = fetch_all_channel_durations(max_workers=10)
    print(f"[Browse] Collected {len(browse_durations)} video durations across {len(CHANNELS)} channels.")

    pruned_count = 0
    if do_prune_dead:
        films, pruned_count = prune_dead_videos(films)

    repaired_count = repair_existing_catalog(
        films,
        browse_durations=browse_durations,
        fetch_watch_fallback=do_backfill,
        repair_parts=do_repair_parts
    )
    stats_updated_count = backfill_catalog_stats(films, refresh_all=do_backfill_stats)

    cleaned_changes = 0
    if do_clean_3d:
        films, cleaned_changes = clean_and_reclassify_catalog(films, fetch_missing_desc=not do_fast)

    # Build lookup index of all known video IDs
    existing_video_ids = set()
    max_film_num = 0
    for f in films:
        m = re.search(r'film_(\d+)', f.get("id", ""))
        if m:
            max_film_num = max(max_film_num, int(m.group(1)))
        for p in f.get("parts", []):
            vid = p.get("id") or p.get("videoId")
            if vid:
                existing_video_ids.add(vid)

    print(f"Loaded {len(films)} films with {len(existing_video_ids)} known video IDs. Max ID: film_{max_film_num}")

    # Step 1: Collect new videos across all channels (RSS first, Innertube browse fallback)
    pending_by_channel = []
    new_vids_to_fetch = []
    rss_exact_pub_by_vid = {}
    for ch in CHANNELS:
        ch_vids = browse_videos_map.get(ch["channel_id"])
        if (do_full_scan or not any(f.get("channelId") == ch["id"] for f in films)) and ch_vids:
            # Historical backfill overlaid with exact second-precision RSS timestamps
            print(f"  [New Channel] Backfilling '{ch['name']}' with {len(ch_vids)} uploads.")
            videos = [dict(v) for v in ch_vids]
            rss_vids = fetch_channel_videos(ch["channel_id"], browse_fallback_videos=None)
            rss_by_id = {rv["videoId"]: rv for rv in rss_vids}
            seen_ch_vids = set()
            for v in videos:
                vid = v["videoId"]
                seen_ch_vids.add(vid)
                rv = rss_by_id.get(vid)
                if rv:
                    if rv.get("published"):
                        v["published"] = rv["published"]
                        v["publishedIsApprox"] = False
                        rss_exact_pub_by_vid[vid] = rv["published"]
                    if not v.get("description") and rv.get("description"):
                        v["description"] = rv["description"]
                    if rv.get("thumbnail"):
                        v["thumbnail"] = rv["thumbnail"]
            for rv in rss_vids:
                if rv.get("published"):
                    rss_exact_pub_by_vid[rv["videoId"]] = rv["published"]
                if rv["videoId"] not in seen_ch_vids:
                    rv_copy = dict(rv)
                    rv_copy["publishedIsApprox"] = False
                    videos.append(rv_copy)
            videos.sort(key=lambda v: parse_iso_utc(v.get("published")) or datetime.min.replace(tzinfo=timezone.utc))
        else:
            videos = fetch_channel_videos(ch["channel_id"], browse_fallback_videos=ch_vids)
            for v in videos:
                if v.get("published") and not v.get("publishedIsApprox"):
                    rss_exact_pub_by_vid[v["videoId"]] = v["published"]
        print(f"Channel '{ch['name']}': {len(videos)} entries.")
        fresh = [v for v in videos if v["videoId"] not in existing_video_ids]
        if fresh:
            pending_by_channel.append((ch, fresh))
            new_vids_to_fetch.extend(v["videoId"] for v in fresh)

    # Step 1b: Upgrade any existing missing or browse-approximate timestamps using RSS (always) and /next (--repair-dates)
    now_utc = datetime.now(timezone.utc)
    date_repaired_count = 0
    remaining_approx_vids = []
    for f in films:
        for p in f.get("parts", []):
            vid = p.get("id") or p.get("videoId")
            cur_pub = p.get("publishedAt")
            if vid and (not cur_pub or _is_approx_iso(cur_pub)) and vid not in rss_exact_pub_by_vid:
                remaining_approx_vids.append(vid)

    repair_stats_map = {}
    if do_repair_dates and remaining_approx_vids:
        print(f"[Date-Repair] Fetching exact publishDate for {len(set(remaining_approx_vids))} approximate videos...")
        repair_stats_map = batch_fetch_stats(list(dict.fromkeys(remaining_approx_vids)), max_workers=20)

    for f in films:
        film_date_changed = False
        for p in f.get("parts", []):
            vid = p.get("id") or p.get("videoId")
            cur_pub = p.get("publishedAt")
            if not vid or (cur_pub and not _is_approx_iso(cur_pub)):
                continue
            new_pub = None
            if vid in rss_exact_pub_by_vid:
                new_pub = rss_exact_pub_by_vid[vid]
            elif do_repair_dates and vid in repair_stats_map:
                exact_pub = repair_stats_map[vid].get("publishDate")
                if exact_pub:
                    new_pub = _choose_accurate_publish_iso(cur_pub, exact_pub, now_utc)
            if new_pub and new_pub != cur_pub:
                p["publishedAt"] = new_pub
                film_date_changed = True
        if film_date_changed or _is_approx_iso(f.get("updatedAt")) or _is_approx_iso(f.get("publishedAt")):
            before_dates = (f.get("publishedAt"), f.get("updatedAt"))
            _recompute_film_dates_from_parts(f)
            if film_date_changed or (f.get("publishedAt"), f.get("updatedAt")) != before_dates:
                recalculate_film_summary(f)
                date_repaired_count += 1
    if date_repaired_count > 0:
        print(f"[Date-Repair] Upgraded timestamps on {date_repaired_count} films.")

    # Step 2: Resolve durations and views/likes for fresh videos
    meta_map = batch_fetch_metadata(new_vids_to_fetch, known_durations=browse_durations, max_workers=10) if new_vids_to_fetch else {}
    new_stats_map = batch_fetch_stats(new_vids_to_fetch, max_workers=12) if new_vids_to_fetch else {}

    new_films_count = 0
    new_parts_count = 0
    new_films_list = []

    for ch, fresh_videos in pending_by_channel:
        ch_id = ch["id"]
        ch_name = ch["name"]

        for v in fresh_videos:
            vid = v["videoId"]
            if vid in existing_video_ids:
                continue

            info = meta_map.get(vid, {})
            st = new_stats_map.get(vid, {})
            real_sec = info.get("durationSec") or st.get("durationSec") or v.get("durationSec") or 0
            # Prefer RSS/API published UTC, then accurate /next or watch publishDate, then relative browse approx
            v_pub = resolve_best_publish_iso(v, info, st, now_utc)
            v_views = st.get("views") if st.get("views") is not None else (v.get("views") or 0)
            v_likes = st.get("likes") if st.get("likes") is not None else 0
            v_title = v["title"]
            raw_desc = v["description"] or st.get("description") or ""
            v_desc = clean_plot_summary(raw_desc, v_title, ch_name)
            v_thumb = v["thumbnail"]

            # Enforce strict 3D film filter (skip 2D audio episodes, <20m clips, 0s streams/premieres)
            if real_sec <= 0 or not is_valid_3d_film_video(v_title, real_sec, channel_id=ch_id, published_at=v_pub):
                print(f"  [Skip 2D/Short] '{v_title}' ({real_sec}s, {vid})")
                continue

            core_title = clean_core_title(v_title)
            s_key = series_grouping_key(v_title)
            part_info = parse_part_info(v_title)
            part_num = part_info["endNum"] if part_info else None
            part_label = part_info["label"] if part_info else "Phần 1"

            # Attempt to merge into an existing series with the same canonical series key (same or related channel)
            matched_film = None
            if len(s_key) >= 6:
                for ef in films + new_films_list:
                    ef_key = series_grouping_key(ef.get("title", ""))
                    if ef_key == s_key:
                        matched_film = ef
                        break
                    elif ef.get("channelId") == ch_id and part_num and part_num > 1 and len(core_title) >= 10:
                        ef_core = clean_core_title(ef.get("title", ""))
                        if len(ef_core) >= 10 and (ef_core.lower() in core_title.lower() or core_title.lower() in ef_core.lower()):
                            matched_film = ef
                            break

            part_dur_str = format_part_duration_hms(real_sec)

            if matched_film:
                existing_parts = matched_film.get("parts", [])
                new_idx = len(existing_parts) + 1
                new_part = {
                    "index": new_idx,
                    "label": part_info["label"] if part_info else f"Phần {new_idx}",
                    "title": v_title,
                    "url": f"https://www.youtube.com/watch?v={vid}",
                    "id": vid,
                    "duration": real_sec,
                    "durationStr": part_dur_str,
                    "publishedAt": v_pub,
                    "views": v_views,
                    "likes": v_likes,
                    "isRedundant": False,
                    "channelId": ch_id,
                    "channelName": ch_name
                }
                existing_parts.append(new_part)
                matched_film["parts"] = existing_parts
                ch_ids = matched_film.get("channelIds") or [matched_film.get("channelId")]
                if ch_id not in ch_ids:
                    ch_ids.append(ch_id)
                matched_film["channelIds"] = [c for c in ch_ids if c]
                recalculate_film_summary(matched_film)
                existing_video_ids.add(vid)
                new_parts_count += 1
                print(f"  [+] Added {new_part['label']} ({part_dur_str or 'N/A'}) to: '{matched_film['title']}' ({vid})")
            else:
                max_film_num += 1
                film_id = f"film_{max_film_num}"
                genres = infer_genres(v_title, v_desc or raw_desc)
                sub_genres = infer_sub_genres(v_title, v_desc or raw_desc)
                total_dur_str = format_total_duration_vi(real_sec)
                dt_pub = parse_iso_utc(v_pub) if v_pub else None
                new_film = {
                    "id": film_id,
                    "title": v_title,
                    "channelId": ch_id,
                    "channelName": ch_name,
                    "channelUrl": ch["url"],
                    "playlistUrl": None,
                    "totalParts": 1,
                    "partsStr": "1 phần (Phần 1)",
                    "totalDurationSec": real_sec,
                    "totalDurationStr": total_dur_str,
                    "totalViews": v_views,
                    "totalLikes": v_likes,
                    "review": v_desc or f"{clean_core_title(v_title)} — Tuyển tập hoạt hình 3D đặc sắc từ kênh {ch_name}.",
                    "genres": genres,
                    "subGenres": sub_genres,
                    "thumbnail": v_thumb,
                    "publishedAt": v_pub,
                    "updatedAt": v_pub,
                    "isRecent24h": bool(dt_pub and -3600 <= (now_utc - dt_pub).total_seconds() <= 86400),
                    "parts": [
                        {
                            "index": 1,
                            "label": part_label,
                            "title": v_title,
                            "url": f"https://www.youtube.com/watch?v={vid}",
                            "id": vid,
                            "duration": real_sec,
                            "durationStr": part_dur_str,
                            "publishedAt": v_pub,
                            "views": v_views,
                            "likes": v_likes,
                            "isRedundant": False
                        }
                    ]
                }
                new_films_list.append(new_film)
                existing_video_ids.add(vid)
                new_films_count += 1
                print(f"  [+] New Film ({total_dur_str}): '{v_title}' ({vid})")

    all_films = new_films_list + films
    prev_sigs = data.get("channelSignatures", {})
    need_group_scan = do_sync_groups or not data.get("channelGroups") or any(not prev_sigs.get(c["id"]) for c in CHANNELS)
    sigs_by_ch = scan_channel_ownership_signatures(
        CHANNELS,
        all_films,
        prev_sigs=prev_sigs,
        extra_stats_by_vid=new_stats_map,
        force_scan=do_sync_groups
    )
    channel_groups = detect_linked_channel_groups(CHANNELS, all_films, sigs_by_ch)
    all_films, merged_group_films = merge_linked_group_films(all_films, channel_groups)
    total_changes = (
        new_films_count
        + new_parts_count
        + repaired_count
        + date_repaired_count
        + pruned_count
        + stats_updated_count
        + cleaned_changes
        + merged_group_films
    )

    # Sort the entire catalog newest-first by real update/publish timestamp so historical backfills land in place
    sorted_films = sorted(
        all_films,
        key=lambda f: parse_iso_utc(f.get("updatedAt") or f.get("publishedAt")) or datetime.min.replace(tzinfo=timezone.utc),
        reverse=True,
    )
    order_changed = [f.get("id") for f in sorted_films] != [f.get("id") for f in films]

    if total_changes == 0 and not need_group_scan and not order_changed and not do_repair_dates:
        print("[Auto-Update] Everything is up to date! No new videos or repairs needed.")
        return

    for f in sorted_films:
        ref_ts = f.get("updatedAt") or f.get("publishedAt")
        dt_ref = parse_iso_utc(ref_ts) if ref_ts else None
        f["isRecent24h"] = bool(dt_ref and -3600 <= (now_utc - dt_ref).total_seconds() <= 86400)
        if "subGenres" not in f:
            f["subGenres"] = infer_sub_genres(f.get("title", ""), f.get("review", ""))

    data["films"] = sorted_films
    sync_channel_meta(data, data["films"], channel_groups=channel_groups, channel_sigs=sigs_by_ch)
    stats["totalFilms"] = len(data["films"])
    stats["lastUpdated"] = datetime.now(timezone.utc).isoformat()
    data["stats"] = stats

    with open(minified_catalog_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, separators=(",", ":"))
    print(f"[Auto-Update] Saved minified '{minified_catalog_path}'.")

    if not do_catalog_only:
        with open(data_js_path, "w", encoding="utf-8") as f:
            f.write(f"window.FILMS_DATA = {json.dumps(data, ensure_ascii=False, indent=2)};\n")
        print(f"[Auto-Update] Saved '{data_js_path}'.")

        if os.path.exists(catalog_json_path):
            with open(catalog_json_path, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            print(f"[Auto-Update] Saved '{catalog_json_path}'.")

        bump_html_cache_version(base_dir)
    print(f"\n[Summary] Added {new_films_count} films, {new_parts_count} parts, repaired {repaired_count} films ({date_repaired_count} dates, pruned {pruned_count}), merged {merged_group_films} cross-group films, groups={len(channel_groups)}.")


if __name__ == "__main__":
    main()
