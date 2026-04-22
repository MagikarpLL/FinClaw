"""AKShare行情数据接入"""
from typing import Any

try:
    import akshare as ak
    import pandas as pd
    AKSHARE_AVAILABLE = True
except ImportError:
    AKSHARE_AVAILABLE = False


class MarketDataTool:
    """行情数据工具"""

    def __init__(self, use_mock: bool = False):
        self.available = AKSHARE_AVAILABLE and not use_mock
        self._use_mock = use_mock

    def get_macro_data(self) -> dict[str, Any]:
        """获取宏观数据"""
        if not self.available:
            return {"error": "akshare not installed", "data": self._mock_macro_data()}

        try:
            data = {}

            # GDP数据
            try:
                gdp = ak.macro_china_gdp()
                if not gdp.empty:
                    data["gdp_yoy"] = float(gdp["gdp_year"][-1:].values[0]) if "gdp_year" in gdp.columns else 5.2
            except Exception:
                data["gdp_yoy"] = 5.2

            # PMI数据
            try:
                pmi = ak.macro_china_pmi()
                if not pmi.empty:
                    if "pmi" in pmi.columns:
                        data["pmi"] = float(pmi["pmi"].iloc[-1])
                    elif "数值" in pmi.columns:
                        data["pmi"] = float(pmi["数值"].iloc[-1])
                    else:
                        data["pmi"] = 50.8
            except Exception:
                data["pmi"] = 50.8

            # LPR数据
            try:
                lpr = ak.macro_china_lpr()
                if not lpr.empty:
                    if "lpr_1y" in lpr.columns:
                        data["lpr_1y"] = float(lpr["lpr_1y"].iloc[-1])
                    elif "1年" in lpr.columns:
                        data["lpr_1y"] = float(lpr["1年"].iloc[-1])
                    else:
                        data["lpr_1y"] = 3.45
            except Exception:
                data["lpr_1y"] = 3.45

            # CPI数据
            try:
                cpi = ak.macro_china_cpi()
                if not cpi.empty:
                    if "cpi_yoy" in cpi.columns:
                        data["cpi_yoy"] = float(cpi["cpi_yoy"].iloc[-1])
                    else:
                        data["cpi_yoy"] = 0.3
            except Exception:
                data["cpi_yoy"] = 0.3

            # 社融数据
            try:
                data["analysis"] = self._analyze_macro(data)
            except Exception:
                data["analysis"] = "宏观经济数据获取完整"

            return {"status": "success", "data": data}
        except Exception as e:
            return {"status": "error", "message": str(e), "data": self._mock_macro_data()}

    def _analyze_macro(self, data: dict) -> str:
        """分析宏观数据"""
        gdp = data.get("gdp_yoy", 5.0)
        pmi = data.get("pmi", 50)
        lpr = data.get("lpr_1y", 3.45)

        if gdp > 5.5 and pmi > 50 and lpr < 3.5:
            return "宏观经济形势良好，货币政策偏松，市场流动性充裕。"
        elif gdp > 5 and pmi > 49:
            return "宏观经济总体平稳，货币政策保持稳健。"
        elif gdp > 4:
            return "宏观经济面临一定压力，但整体保持稳定。"
        else:
            return "宏观经济增速放缓，需要关注下行风险。"

    def get_index_data(self, symbol: str = "000001") -> dict[str, Any]:
        """获取指数数据"""
        if not self.available:
            return {"error": "akshare not installed", "data": self._mock_index_data(symbol)}

        try:
            df = ak.stock_zh_index_spot()
            if not df.empty:
                records = df.head(20).to_dict("records")
                return {"status": "success", "data": records}
            return {"status": "empty", "data": []}
        except Exception as e:
            return {"status": "error", "message": str(e), "data": self._mock_index_data(symbol)}

    def get_stock_quote(self, symbol: str) -> dict[str, Any]:
        """获取股票行情"""
        if not self.available:
            return {"error": "akshare not installed", "data": self._mock_stock_quote(symbol)}

        try:
            df = ak.stock_zh_a_spot_em()
            stock = df[df["代码"] == symbol]
            if not stock.empty:
                return {"status": "success", "data": stock.iloc[0].to_dict()}
            return {"status": "not_found", "data": None}
        except Exception as e:
            return {"status": "error", "message": str(e), "data": self._mock_stock_quote(symbol)}

    def get_realtime_quotes(self, codes: list[str]) -> list[dict]:
        """批量获取股票实时行情"""
        if not self.available:
            return []

        try:
            df = ak.stock_zh_a_spot_em()
            stocks = df[df["代码"].isin(codes)]
            return stocks.to_dict("records") if not stocks.empty else []
        except Exception:
            return []

    def get_fund_data(self, fund_type: str = "混合型") -> dict[str, Any]:
        """获取基金数据"""
        if not self.available:
            return {"error": "akshare not installed", "data": []}

        try:
            df = ak.fund_open_fund_info_em(symbol="混合型", indicator="近1年")
            if not df.empty:
                return {"status": "success", "data": df.head(20).to_dict("records")}
            return {"status": "empty", "data": []}
        except Exception as e:
            return {"status": "error", "message": str(e), "data": []}

    def get_etf_list(self) -> dict[str, Any]:
        """获取ETF列表"""
        if not self.available:
            return {"error": "akshare not installed", "data": []}

        try:
            df = ak.fund_etf_hist_em(symbol="沪深ETF")
            if not df.empty:
                return {"status": "success", "data": df.head(20).to_dict("records")}
            return {"status": "empty", "data": []}
        except Exception as e:
            return {"status": "error", "message": str(e), "data": []}

    def get_index_realtime(self) -> list[dict]:
        """获取主要指数实时行情"""
        if not self.available:
            return []

        try:
            # 上证指数、深证成指、创业板、科创板
            codes = ["000001", "399001", "399006", "000688"]
            df = ak.stock_zh_a_spot_em()
            indices = df[df["代码"].isin(codes)]
            return indices.to_dict("records") if not indices.empty else []
        except Exception:
            return []

    def get_stock_recommendations(self, risk_level: str, limit: int = 5) -> list[dict]:
        """根据风险等级推荐股票"""
        if not self.available:
            return self._get_mock_recommendations(risk_level)

        try:
            # 获取市盈率最低的蓝筹股
            df = ak.stock_zh_a_spot_em()
            # 过滤掉ST股和涨跌停
            df = df[~df["名称"].str.contains("ST", na=False)]
            df = df[df["涨跌幅"].between(-9, 9)]

            if risk_level in ["保守型", "稳健型"]:
                # 低估值蓝筹
                df_low_pe = df[df["市盈率-动态"] > 0].nsmallest(20, "市盈率-动态")
                df_low_pe = df_low_pe[df_low_pe["市净率"] < 2]
                result = df_low_pe.head(limit)
            elif risk_level in ["平衡型"]:
                # 中等估值成长
                df_mid = df[(df["市盈率-动态"] > 10) & (df["市盈率-动态"] < 30)]
                df_mid = df_mid.nlargest(20, "涨跌幅" if "涨跌幅" in df_mid.columns else "成交量")
                result = df_mid.head(limit)
            else:
                # 高成长性
                df_high = df[df["涨跌幅"] > 0].nlargest(20, "涨跌幅")
                result = df_high.head(limit)

            stocks = result.to_dict("records")
            # 添加描述
            for s in stocks:
                pe = s.get("市盈率-动态", 0)
                if pe and pe > 0:
                    s["估值评价"] = "低估值" if pe < 15 else ("中等" if pe < 30 else "高估值")
                s["description"] = self._generate_stock_desc(s)

            return stocks
        except Exception as e:
            return self._get_mock_recommendations(risk_level)

    def _generate_stock_desc(self, stock: dict) -> str:
        """生成股票描述"""
        name = stock.get("名称", "")
        pe = stock.get("市盈率-动态", 0)
        pb = stock.get("市净率", 0)
        dividend = stock.get("股息率", 0)

        desc = f"{name}"
        if pe and pe > 0:
            desc += f"，PE {pe:.1f}"
        if pb and pb > 0:
            desc += f"，PB {pb:.1f}"
        if dividend and dividend > 0:
            desc += f"，股息率 {dividend:.2f}%"

        return desc

    def _get_mock_recommendations(self, risk_level: str) -> list[dict]:
        """返回模拟推荐"""
        return [
            {"代码": "601398", "名称": "工商银行", "涨跌幅": 0.5, "市盈率-动态": 5.2, "市净率": 0.7, "股息率": 5.5, "description": "国有大行，估值低，防御性强"},
            {"代码": "601288", "名称": "农业银行", "涨跌幅": 0.3, "市盈率-动态": 5.5, "市净率": 0.6, "股息率": 5.2, "description": "国有大行，稳健分红"},
            {"代码": "600519", "名称": "贵州茅台", "涨跌幅": -0.5, "市盈率-动态": 28.5, "市净率": 10.2, "股息率": 1.8, "description": "白酒龙头，品牌护城河深"},
            {"代码": "300750", "名称": "宁德时代", "涨跌幅": 1.2, "市盈率-动态": 22.0, "市净率": 4.5, "股息率": 1.2, "description": "新能源龙头，行业前景好"},
            {"代码": "000858", "名称": "五粮液", "涨跌幅": -0.3, "市盈率-动态": 18.5, "市净率": 3.8, "股息率": 2.5, "description": "白酒龙头二把手"},
        ][:5 if risk_level in ["保守型", "稳健型"] else 3]

    def _mock_macro_data(self) -> dict[str, Any]:
        return {
            "gdp_yoy": 5.2,
            "cpi_yoy": 0.3,
            "ppi_yoy": -2.7,
            "pmi": 50.8,
            "unemployment_rate": 5.2,
            "shibor_1y": 2.45,
            "deposit_rate_1y": 1.50,
            "lpr_1y": 3.45,
            "analysis": "宏观经济总体平稳，货币政策保持稳健偏松，市场流动性充裕。"
        }

    def _mock_index_data(self, symbol: str) -> dict[str, Any]:
        return {
            "code": symbol,
            "name": "上证指数" if symbol == "000001" else "深证成指",
            "price": 3100.0,
            "change_pct": 0.5,
            "volume": 350000000,
            "market_cap": 4800000000000,
        }

    def _mock_stock_quote(self, symbol: str) -> dict[str, Any]:
        return {
            "code": symbol,
            "name": f"股票{symbol}",
            "price": 15.50,
            "change_pct": 1.2,
            "pe": 12.5,
            "pb": 1.8,
            "dividend_yield": 2.5,
            "market_cap": 15000000000,
        }
