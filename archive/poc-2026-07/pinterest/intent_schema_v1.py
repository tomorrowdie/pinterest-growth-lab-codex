"""
================================================================================
 Auto Pilot — Cross-Platform Intent Schema  v1.0
 Anergy Academy / Panda Ocean Inc.
================================================================================

 目的 / PURPOSE
 --------------
 呢個 file 係 Idea Discovery Layer 嘅 foundation。佢做兩件事：

   LAYER 1 (RAW)        : 每個 platform 抽返嚟嘅原始 data shape。
   LAYER 2 (NORMALIZED) : 共通語言 —— 將每個 platform 嘅 native signal
                          翻譯做統一嘅 "intent strength"，downstream
                          (Opportunity Score / Apple-to-Apple) 先唔會撈亂。

 LAYER 2 先係個 moat。唔好淨係存 raw count (save_count, total...)，
 要存「呢個數值代表 buyer journey 邊一 stage」。

 點用 / HOW TO USE (你 + Cowork 嘅 workflow)
 -------------------------------------------
   1. 去每個 channel 嘅 API doc，將 endpoint 貼落對應嘅 ENDPOINT REGISTRY。
      (Sorftime 18 個已經 pre-fill 咗，照住個 pattern 填其他。)
   2. 對住每個 endpoint 嘅 response，填返 LAYER 1 raw model 嘅 field。
   3. 喺 NORMALIZATION 嗰段寫 mapper：raw field -> IntentSignal。
   4. Provider ABC 已經定好 interface，Cowork 實作 collector 唔會行差。

 設計原則 / DESIGN PRINCIPLES
 ---------------------------
   - Provider abstraction：data source 可換 (pytrends -> Google alpha)，
     business logic 不變。
   - Cache policy 內建：Sorftime 係唯一 per-call 成本嘅 layer，一定要 cache。
   - 全部 signal 標註 intent_stage + source_endpoint + cache_policy。

 Python 3.11+ / Pydantic v2
================================================================================
"""

from __future__ import annotations

import hashlib
import json
import time
from abc import ABC, abstractmethod
from datetime import datetime, timezone
from enum import Enum
from typing import Any, Optional

from pydantic import BaseModel, Field


# ==============================================================================
#  CONFIG  ——  base URL / rate limit / 全域常數
# ==============================================================================

class ServiceConfig:
    """每個 source 嘅 base URL + rate limit。Rate limit 影響 caching 策略。"""

    # --- Sorftime (西柚洞察 OpenAPI) ---
    SORFTIME_BASE_URL = "https://openapi.xydc.com"      # v1
    SORFTIME_RATE_LIMIT_PER_MIN = 40                    # 超出 -> 429, 睇 Retry-After
    SORFTIME_TIMESTAMP_SKEW_SEC = 300                   # client/server 時差上限 5 min

    # --- eBay Browse API ---
    EBAY_BASE_URL = "https://api.ebay.com/buy/browse/v1"
    EBAY_RATE_LIMIT_PER_DAY = 5000                      # default tier

    # --- Pinterest API v5 ---
    PINTEREST_BASE_URL = "https://api.pinterest.com/v5"
    PINTEREST_RATE_LIMIT_PER_DAY = 1000                 # Trial tier

    # --- Google Trends ---
    GOOGLE_TRENDS_ALPHA_BASE_URL = "https://trends.googleapis.com"  # alpha (pending)
    # pytrends 係 fallback，冇固定 base URL (library)


# ==============================================================================
#  ENUMS  ——  統一詞彙
# ==============================================================================

class Platform(str, Enum):
    SORFTIME = "sorftime"
    EBAY = "ebay"
    PINTEREST = "pinterest"
    GOOGLE_TRENDS = "google_trends"
    YOUTUBE = "youtube"            # 你 console enable 緊，留 slot


class IntentStage(str, Enum):
    """
    Buyer journey funnel —— 跨平台共通語言。
    每個 signal 一定要 map 落其中一個 stage。
    呢個 ordering 由「最早 / 最低精度」到「最遲 / 最高精度」。
    """
    INSPIRATION       = "inspiration"        # 仲未 search，視覺啟發 (Pinterest trending)
    SOLUTION_AWARE    = "solution_aware"     # 主動研究方案 (YouTube unboxing/review)
    CONSIDERATION     = "consideration"      # 比較中 / macro 興趣 (Google Trends, PIN keyword metric)
    VALIDATED_DEMAND  = "validated_demand"   # 有人真係畀錢 (eBay sold/active listing)
    PURCHASE_INTENT   = "purchase_intent"    # Amazon 買家搜尋 (Sorftime ABA, reverse keyword)
    COMPETITION       = "competition"        # 市場飽和度 (Sorftime BSR, traffic score)


class TrendType(str, Enum):
    """Pinterest trending keywords + 通用趨勢類型。"""
    GROWING  = "growing"
    MONTHLY  = "monthly"
    YEARLY   = "yearly"
    SEASONAL = "seasonal"


class Region(str, Enum):
    """你客戶主要市場。HK/SEA 喺部分 platform 冇 -> 用 US 做 proxy。"""
    US = "US"
    CA = "CA"
    JP = "JP"
    DE = "DE"
    UK = "GB"
    # 注意: Pinterest trending / Google Trends alpha 嘅 region coverage 要逐個 confirm


# ==============================================================================
#  ENDPOINT REGISTRY  ——  ⭐ 你貼 endpoint 嘅地方 ⭐
# ==============================================================================
#
#  每個 entry 格式:
#     "internal_key": {
#         "stage": IntentStage,        # 呢個 endpoint 主要產生邊個 intent stage
#         "layer": "L1/L2/L3/L4",      # (Sorftime 專用) funnel 層
#         "doc": "<API doc URL>",      # source of truth
#         "path": "<actual API path>", # 你去 doc 確認後填 (Sorftime 要逐個入 doc 攞)
#         "cache_ttl_days": int,       # cache 幾耐
#     }
#
#  Sorftime 18 個已 pre-fill (doc URL + stage + layer + 建議 cache)。
#  "path" 留空 = 要你入 doc page 確認實際 request path 先填。
# ==============================================================================

SORFTIME_ENDPOINTS: dict[str, dict[str, Any]] = {
    # ---------- L1  基礎錨點 (seed product 解析) ----------
    "asin_product_info": {
        "stage": IntentStage.COMPETITION, "layer": "L1",
        "doc": "https://openapi-doc.xydc.com/335282030e0", "path": "",
        "cache_ttl_days": 14, "cn": "asin商品信息",
    },
    "asin_variants": {
        "stage": IntentStage.COMPETITION, "layer": "L1",
        "doc": "https://openapi-doc.xydc.com/370838212e0", "path": "",
        "cache_ttl_days": 30, "cn": "获取asin变体",
    },
    "asin_traffic_score": {
        "stage": IntentStage.COMPETITION, "layer": "L1",
        "doc": "https://openapi-doc.xydc.com/312439564e0", "path": "",
        "cache_ttl_days": 7, "cn": "asin流量得分",
    },

    # ---------- L2  反查橋樑 ⭐ (ASIN -> keyword phrase universe / Apple-to-Apple core) ----------
    "asin_reverse_keywords_daily": {
        "stage": IntentStage.PURCHASE_INTENT, "layer": "L2",
        "doc": "https://openapi-doc.xydc.com/331502595e0", "path": "",
        "cache_ttl_days": 7, "cn": "asin反查关键词列表（最近天）",
    },
    "asin_reverse_keywords_monthly": {
        "stage": IntentStage.PURCHASE_INTENT, "layer": "L2",
        "doc": "https://openapi-doc.xydc.com/331594504e0", "path": "",
        "cache_ttl_days": 30, "cn": "asin反查关键词列表（月）",
    },

    # ---------- L3  關鍵詞情報 ⭐ (buyer intent core, ABA = crown jewel) ----------
    "keyword_analysis_daily": {
        "stage": IntentStage.PURCHASE_INTENT, "layer": "L3",
        "doc": "https://openapi-doc.xydc.com/451262166e0", "path": "",
        "cache_ttl_days": 7, "cn": "关键词分析列表（最近天）",
    },
    "keyword_analysis_monthly": {
        "stage": IntentStage.PURCHASE_INTENT, "layer": "L3",
        "doc": "https://openapi-doc.xydc.com/451506681e0", "path": "",
        "cache_ttl_days": 30, "cn": "关键词分析列表（月）",
    },
    "keyword_aba_trend_weekly": {  # ⭐⭐ Amazon 官方搜尋頻率 = 最接近真實 search volume
        "stage": IntentStage.PURCHASE_INTENT, "layer": "L3",
        "doc": "https://openapi-doc.xydc.com/333362889e0", "path": "",
        "cache_ttl_days": 7, "cn": "关键词ABA数据趋势（周）",
    },
    "keyword_info_weekly": {
        "stage": IntentStage.PURCHASE_INTENT, "layer": "L3",
        "doc": "https://openapi-doc.xydc.com/333379279e0", "path": "",
        "cache_ttl_days": 7, "cn": "关键词信息（最近一周）",
    },

    # ---------- L4  趨勢動量 (timing / momentum, 最食 quota -> lazy load + heavy cache) ----------
    "asin_basic_trend_daily": {
        "stage": IntentStage.COMPETITION, "layer": "L4",
        "doc": "https://openapi-doc.xydc.com/325279983e0", "path": "",
        "cache_ttl_days": 3, "cn": "asin基础信息变动趋势（天）",
    },
    "asin_traffic_score_trend_daily": {
        "stage": IntentStage.COMPETITION, "layer": "L4",
        "doc": "https://openapi-doc.xydc.com/326002208e0", "path": "",
        "cache_ttl_days": 3, "cn": "asin流量得分趋势（天）",
    },
    "asin_ad_trend_daily": {
        "stage": IntentStage.COMPETITION, "layer": "L4",
        "doc": "https://openapi-doc.xydc.com/326115660e0", "path": "",
        "cache_ttl_days": 3, "cn": "asin广告信息变动趋势（天）",
    },
    "asin_bsr_trend_daily": {
        "stage": IntentStage.COMPETITION, "layer": "L4",
        "doc": "https://openapi-doc.xydc.com/327781736e0", "path": "",
        "cache_ttl_days": 3, "cn": "asin BSR排名趋势（天）",
    },
    "asin_order_volume_trend_monthly": {  # 真實銷量 proxy -> validated demand
        "stage": IntentStage.VALIDATED_DEMAND, "layer": "L4",
        "doc": "https://openapi-doc.xydc.com/328160994e0", "path": "",
        "cache_ttl_days": 14, "cn": "asin订单量趋势（月）",
    },
    "asin_product_trend_daily": {
        "stage": IntentStage.COMPETITION, "layer": "L4",
        "doc": "https://openapi-doc.xydc.com/331311535e0", "path": "",
        "cache_ttl_days": 3, "cn": "asin商品信息趋势图（天）",
    },
    "asin_keyword_traffic_trend_daily": {
        "stage": IntentStage.PURCHASE_INTENT, "layer": "L4",
        "doc": "https://openapi-doc.xydc.com/327911125e0", "path": "",
        "cache_ttl_days": 3, "cn": "asin词流量趋势（天）",
    },
    "asin_keyword_rank_trend_daily": {
        "stage": IntentStage.PURCHASE_INTENT, "layer": "L4",
        "doc": "https://openapi-doc.xydc.com/329420765e0", "path": "",
        "cache_ttl_days": 3, "cn": "asin词排名趋势（天）",
    },
    "asin_keyword_rank_trend_hourly": {
        "stage": IntentStage.PURCHASE_INTENT, "layer": "L4",
        "doc": "https://openapi-doc.xydc.com/332071833e0", "path": "",
        "cache_ttl_days": 1, "cn": "asin词排名趋势（小时）",
    },
}

# ---- eBay (貼 endpoint：去 developer.ebay.com/api-docs/buy/browse) ----
EBAY_ENDPOINTS: dict[str, dict[str, Any]] = {
    "item_summary_search": {
        "stage": IntentStage.VALIDATED_DEMAND,
        "doc": "https://developer.ebay.com/api-docs/buy/browse/resources/item_summary/methods/search",
        "path": "/item_summary/search",   # GET ?q=&limit=
        "cache_ttl_days": 7,
    },
    "get_item": {
        "stage": IntentStage.VALIDATED_DEMAND,
        "doc": "https://developer.ebay.com/api-docs/buy/browse/resources/item/methods/getItem",
        "path": "/item/{item_id}",        # 第二層 enrichment (full description / specifics)
        "cache_ttl_days": 14,
    },
    # TODO(John): 如要 cross-sell / also-bought signal,貼 marketing endpoint 落呢度
}

# ---- Pinterest v5 (貼 endpoint：developers.pinterest.com/docs/api/v5) ----
PINTEREST_ENDPOINTS: dict[str, dict[str, Any]] = {
    "trending_keywords": {   # ⭐ pre-search visual demand + demographics
        "stage": IntentStage.INSPIRATION,
        "doc": "https://developers.pinterest.com/docs/api/v5/trending_keywords-list",
        "path": "/trends/keywords/{region}/top/{trend_type}",  # GET, scope: user_accounts:read
        "cache_ttl_days": 3,
    },
    "country_keyword_metrics": {  # seed keyword 喺 Pinterest 嘅 demand metric
        "stage": IntentStage.CONSIDERATION,
        "doc": "https://developers.pinterest.com/docs/api/v5/country_keywords_metrics-get",
        "path": "",  # TODO(John): 入 doc 確認 path
        "cache_ttl_days": 7,
    },
    "pin_search": {  # visual content (CLIP embedding + description NLP)
        "stage": IntentStage.INSPIRATION,
        "doc": "https://developers.pinterest.com/docs/api/v5/search",
        "path": "",  # TODO(John): scope pins:read
        "cache_ttl_days": 7,
    },
    # TODO(John): boards (curation theme) -> 貼落呢度
}

# ---- Google Trends (alpha pending；pytrends 做 fallback) ----
GOOGLE_TRENDS_ENDPOINTS: dict[str, dict[str, Any]] = {
    "interest_over_time": {
        "stage": IntentStage.CONSIDERATION,
        "doc": "https://developers.google.com/search/blog/2025/07/trends-api",
        "path": "",  # alpha 批咗先填；fallback 用 pytrends.interest_over_time()
        "cache_ttl_days": 7,
    },
    "related_queries": {
        "stage": IntentStage.CONSIDERATION,
        "doc": "https://developers.google.com/search/blog/2025/07/trends-api",
        "path": "",  # fallback: pytrends.related_queries()
        "cache_ttl_days": 7,
    },
}


# ==============================================================================
#  CACHE POLICY
# ==============================================================================

class CachePolicy(BaseModel):
    """
    Sorftime 係唯一 per-call 有成本 (食 quota) 嘅 source -> cache 一定要做。
    免費 API 都 cache 嚟慳 rate limit。
    """
    ttl_days: int = Field(..., description="cache 有效期 (日)")
    key_template: str = Field(..., description="cache key,例: 'sorftime:asin:{asin}:product_info'")
    rationale: str = Field(default="", description="點解揀呢個 TTL")


# ==============================================================================
#  LAYER 1 — RAW MODELS  (每個 platform 原始 response shape)
#  ⚠️ 下面 field 係 starting point。你貼 endpoint 後對住真實 response 補完。
# ==============================================================================

class RawRecord(BaseModel):
    """所有 raw record 嘅共通 metadata。"""
    platform: Platform
    internal_key: str = Field(..., description="ENDPOINT REGISTRY 入面個 key")
    captured_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    request_params: dict[str, Any] = Field(default_factory=dict)
    raw_payload: dict[str, Any] = Field(default_factory=dict, description="原始 JSON,先唔好掉")


class SorftimeReverseKeywordRow(BaseModel):
    """L2 反查關鍵詞單行 —— Apple-to-Apple 嘅 phrase universe 基礎。"""
    keyword: str
    # TODO(John): 對住 asin反查关键词 response 補 field,例如:
    # search_volume: Optional[int] = None
    # rank: Optional[int] = None
    # relevance_score: Optional[float] = None
    extra: dict[str, Any] = Field(default_factory=dict)


class SorftimeAbaRow(BaseModel):
    """L3 ABA 週趨勢單行 —— Amazon 官方搜尋頻率 (crown jewel)。"""
    keyword: str
    week: Optional[str] = None
    # TODO(John): 對住 关键词ABA数据趋势 response 補 field,例如:
    # search_frequency_rank: Optional[int] = None   # 數字越細 = 越熱門
    # top3_click_share: Optional[float] = None
    extra: dict[str, Any] = Field(default_factory=dict)


class EbayItemSummary(BaseModel):
    """eBay Browse search 單件 item —— validated demand。(已對住真實 response 確認)"""
    item_id: str
    title: str
    price_value: Optional[float] = None
    price_currency: Optional[str] = None
    condition: Optional[str] = None             # eBay 獨有: new vs used
    buying_options: list[str] = Field(default_factory=list)  # auction / fixed
    discount_percentage: Optional[float] = None  # marketingPrice -> 議價空間 signal
    seller_username: Optional[str] = None
    seller_feedback_pct: Optional[float] = None
    seller_feedback_score: Optional[int] = None
    image_url: Optional[str] = None
    leaf_category_ids: list[str] = Field(default_factory=list)
    item_href: Optional[str] = None             # 第二層 enrichment 入口


class PinterestTrendingKeyword(BaseModel):
    """Pinterest trending keyword —— pre-search visual demand。"""
    keyword: str
    trend_type: TrendType
    region: Region
    # TODO(John): 對住 trending_keywords response 補:
    # pct_growth: Optional[float] = None
    age_distribution: dict[str, float] = Field(default_factory=dict)
    gender_distribution: dict[str, float] = Field(default_factory=dict)
    has_prediction: Optional[bool] = None
    extra: dict[str, Any] = Field(default_factory=dict)


class GoogleTrendPoint(BaseModel):
    """Google Trends interest-over-time 單點 —— macro tailwind。"""
    keyword: str
    region: Region
    date: str
    interest: float   # 0-100 relative


# ==============================================================================
#  LAYER 2 — NORMALIZED INTENT SCHEMA  (個 moat)
#  每個 platform 嘅 signal 全部翻譯成呢個共通 shape。
# ==============================================================================

class IntentSignal(BaseModel):
    """
    跨平台共通信號。downstream (Opportunity Score / Apple-to-Apple) 只食呢個,
    唔直接掂 raw model。

    關鍵: signal_name 用語意命名,唔好用 platform 嘅原始 field 名。
      ✅ "amazon_search_frequency"   ❌ "aba_rank"
      ✅ "visual_inspiration_volume"  ❌ "pin_save_count"
    """
    platform: Platform
    intent_stage: IntentStage
    signal_name: str = Field(..., description="語意命名,跨平台一致")
    subject: str = Field(..., description="呢個 signal 講緊邊個 keyword / asin / product")

    raw_value: float | str = Field(..., description="原始數值 (審計用)")
    normalized_strength: Optional[float] = Field(
        default=None, ge=0.0, le=1.0,
        description="0-1,跨平台可比。⚠️ 要 per-platform calibration,唔可以 hardcode")
    confidence: float = Field(default=1.0, ge=0.0, le=1.0, description="data 質量 / 新鮮度")

    source_platform_endpoint: str = Field(..., description="ENDPOINT REGISTRY 個 key")
    captured_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    cache_policy: Optional[CachePolicy] = None


# ==============================================================================
#  UNIFIED OPPORTUNITY RECORD  (Idea Discovery 一個 run 嘅最終輸出)
# ==============================================================================

class OpportunityRecord(BaseModel):
    """
    一個 seed (ASIN / keyword / niche) 跑完成個 pipeline 嘅輸出。
    呢個 record 餵落 Opportunity Score 引擎 + Apple-to-Apple cluster。
    """
    seed: str
    seed_type: str = Field(..., description="'asin' | 'keyword' | 'niche'")
    run_id: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    # 所有 platform 嘅 normalized signal 集合喺度
    signals: list[IntentSignal] = Field(default_factory=list)

    # 按 funnel stage roll-up (方便 scoring)
    def signals_by_stage(self, stage: IntentStage) -> list[IntentSignal]:
        return [s for s in self.signals if s.intent_stage == stage]

    # Apple-to-Apple competitor 池 (由 Sorftime reverse keyword + eBay 拼出)
    competitor_asins: list[str] = Field(default_factory=list)
    competitor_keywords: list[str] = Field(default_factory=list)


# ==============================================================================
#  PROVIDER ABSTRACTION  (ABC)  ——  Cowork 照住 interface 實作 collector
#  data source 可換 (pytrends -> Google alpha),downstream 不變。
# ==============================================================================

class AmazonIntelProvider(ABC):
    """Sorftime 實作呢個。將來換 data source 唔影響 pipeline。"""

    @abstractmethod
    def product_info(self, asin: str, region: Region) -> RawRecord: ...

    @abstractmethod
    def reverse_keywords(self, asin: str, region: Region) -> list[SorftimeReverseKeywordRow]: ...

    @abstractmethod
    def aba_trend(self, keyword: str, region: Region) -> list[SorftimeAbaRow]: ...

    @abstractmethod
    def to_signals(self, raw: RawRecord) -> list[IntentSignal]:
        """raw -> normalized。⭐ 個 moat 嘅核心邏輯喺呢度。"""
        ...


class MarketplaceProvider(ABC):
    """eBay 實作 (validated demand)。"""

    @abstractmethod
    def search(self, query: str, region: Region, limit: int = 50) -> list[EbayItemSummary]: ...

    @abstractmethod
    def to_signals(self, items: list[EbayItemSummary], subject: str) -> list[IntentSignal]: ...


class VisualTrendProvider(ABC):
    """Pinterest 實作 (inspiration / pre-search demand)。"""

    @abstractmethod
    def trending_keywords(self, region: Region, trend_type: TrendType) -> list[PinterestTrendingKeyword]: ...

    @abstractmethod
    def keyword_metrics(self, keyword: str, region: Region) -> dict[str, Any]: ...

    @abstractmethod
    def to_signals(self, rows: list[PinterestTrendingKeyword]) -> list[IntentSignal]: ...


class MacroTrendProvider(ABC):
    """
    Google Trends。兩個實作:
      - PytrendsProvider          (今日用,fallback)
      - GoogleTrendsAlphaProvider (alpha 批咗轉)
    """

    @abstractmethod
    def interest_over_time(self, keyword: str, region: Region, timeframe: str) -> list[GoogleTrendPoint]: ...

    @abstractmethod
    def to_signals(self, points: list[GoogleTrendPoint], subject: str) -> list[IntentSignal]: ...


# ==============================================================================
#  SORFTIME AUTH HELPER  ——  working 簽名 (照接入指引實作好)
#  簽名 = SHA256(client_id + timestamp + client_secret + request_body)
#  request_body 要有序序列化: sort_keys=True, separators=(',', ':')
# ==============================================================================

class SorftimeSigner:
    """
    用法:
        signer = SorftimeSigner(client_id, client_secret)   # 由環境變量讀,唔好 hardcode
        headers, body_str = signer.build("post body dict")
        requests.post(url, headers=headers, data=body_str)
    """

    def __init__(self, client_id: str, client_secret: str):
        assert len(client_id) == 16, "Client ID 必須 16 位"
        assert len(client_secret) == 24, "Client Secret 必須 24 位"
        self.client_id = client_id
        self._secret = client_secret

    def _serialize(self, body: dict[str, Any]) -> str:
        # 必須同 server 一致: 字典序、無多餘空格
        return json.dumps(body, separators=(",", ":"), sort_keys=True)

    def build(self, body: Optional[dict[str, Any]] = None) -> tuple[dict[str, str], str]:
        body = body or {}
        body_str = self._serialize(body)
        ts = str(int(time.time()))                          # 秒級 UNIX
        sign_str = f"{self.client_id}{ts}{self._secret}{body_str}"
        sign = hashlib.sha256(sign_str.encode("utf-8")).hexdigest()  # 小寫 hex
        headers = {
            "X-Client-Id": self.client_id,
            "X-Timestamp": ts,
            "X-Sign": sign,
            "Content-Type": "application/json",
        }
        return headers, body_str


# ==============================================================================
#  NORMALIZATION 指引 (你 + Cowork 寫 mapper 嗰陣參考)
# ==============================================================================
#
#  每個 platform 嘅 to_signals() 要做嘅嘢:
#
#  Sorftime ABA:
#    search_frequency_rank (數字細=熱門) -> normalized_strength = 1 - rank/max_rank
#    signal_name = "amazon_search_frequency", stage = PURCHASE_INTENT
#
#  eBay:
#    listing total + sold velocity -> normalized_strength
#    signal_name = "marketplace_validated_demand", stage = VALIDATED_DEMAND
#    discount_percentage -> 另一條 signal "price_pressure", stage = COMPETITION
#
#  Pinterest trending (growing):
#    pct_growth -> normalized_strength
#    signal_name = "visual_inspiration_momentum", stage = INSPIRATION
#    demographics -> 唔係 signal,係 persona metadata,存落 OpportunityRecord
#
#  Google Trends:
#    interest slope (近 90 日斜率) -> normalized_strength
#    signal_name = "macro_search_interest", stage = CONSIDERATION
#
#  ⚠️ normalized_strength 嘅 calibration 唔可以 hardcode magic number。
#     建議: 每個 platform 各自 keep 一個 rolling distribution (percentile),
#     用 percentile rank 做 normalized_strength,先至跨平台可比。
# ==============================================================================


if __name__ == "__main__":
    # --- smoke test: schema 行得通 + 簽名 helper work ---
    sig = IntentSignal(
        platform=Platform.SORFTIME,
        intent_stage=IntentStage.PURCHASE_INTENT,
        signal_name="amazon_search_frequency",
        subject="toe socks",
        raw_value=1234,
        normalized_strength=0.82,
        confidence=0.95,
        source_platform_endpoint="keyword_aba_trend_weekly",
    )
    rec = OpportunityRecord(seed="toe socks", seed_type="keyword", run_id="run_0001")
    rec.signals.append(sig)

    signer = SorftimeSigner("a" * 16, "b" * 24)
    headers, body = signer.build({"asin": "B0XXXX", "marketplace": "US"})

    print("✅ Schema OK")
    print("   signals:", len(rec.signals), "| purchase_intent:",
          len(rec.signals_by_stage(IntentStage.PURCHASE_INTENT)))
    print("   sign headers keys:", list(headers.keys()))
    print("   sample sign:", headers["X-Sign"][:16], "...")
    print("   Sorftime endpoints registered:", len(SORFTIME_ENDPOINTS))
    print("   eBay endpoints:", len(EBAY_ENDPOINTS),
          "| Pinterest:", len(PINTEREST_ENDPOINTS),
          "| GoogleTrends:", len(GOOGLE_TRENDS_ENDPOINTS))
