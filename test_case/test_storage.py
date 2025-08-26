import allure
import pytest
import os
import sys
import logging
from pytest_assume.plugin import assume
from faker import Faker
from utils.mysql_util import PyMySql
from utils.log_util import setup_logger
from api_key.apikey import ApiKey

# 初始化日志
logg, log_file = setup_logger()


@allure.epic("添加客户-添加商品-其他入库")
class TestTree:
    khbianma = None
    shpbianma = None

    def setup_method(self):
        """每个测试方法前的初始化"""
        try:
            logging.info('===== 测试方法开始 =====')
            self.db = PyMySql()
            self.fk = Faker(locale='zh_CN')
            self.ak = ApiKey()
        except Exception as e:
            logging.error(f"初始化失败: {str(e)}")
            raise

    def teardown_method(self):
        """每个测试方法后的清理"""
        try:
            if hasattr(self, 'db'):
                self.db.close()
            logging.info('===== 测试方法结束 =====')
        except Exception as e:
            logging.error(f"清理失败: {str(e)}")
            raise

    def _backup_tables(self):
        """备份关键表"""
        try:
            self.db.exec("DROP TABLE IF EXISTS md_cus_back")
            self.db.exec("DROP TABLE IF EXISTS md_goods_back")
            self.db.exec("DROP TABLE IF EXISTS wm_im_notice_h_back")

            self.db.exec("CREATE TABLE md_cus_back AS SELECT * FROM md_cus")
            self.db.exec("CREATE TABLE md_goods_back AS SELECT * FROM md_goods")
            self.db.exec("CREATE TABLE wm_im_notice_h_back AS SELECT * FROM wm_im_notice_h")
        except Exception as e:
            logging.error(f"备份表失败: {str(e)}")
            raise

    def _restore_tables(self):
        """恢复关键表并清理备份"""
        try:
            # 清空目标表
            self.db.exec("TRUNCATE TABLE md_cus")
            self.db.exec("TRUNCATE TABLE md_goods")
            self.db.exec("TRUNCATE TABLE wm_im_notice_h")

            # 恢复数据
            self.db.exec("INSERT INTO md_cus SELECT * FROM md_cus_back")
            self.db.exec("INSERT INTO md_goods SELECT * FROM md_goods_back")
            self.db.exec("INSERT INTO wm_im_notice_h SELECT * FROM wm_im_notice_h_back")

            # 删除备份表
            self.db.exec("DROP TABLE IF EXISTS md_cus_back")
            self.db.exec("DROP TABLE IF EXISTS md_goods_back")
            self.db.exec("DROP TABLE IF EXISTS wm_im_notice_h_back")
        except Exception as e:
            logging.error(f"恢复表失败: {str(e)}")
            raise

    @allure.feature("01.添加客户-添加商品-其他入库")
    @pytest.mark.storage
    @pytest.mark.wms_all
    @pytest.mark.order(1)
    def test_add(self):
        """测试添加客户"""
        try:
            # 备份表数据
            self._backup_tables()

            # 准备测试数据
            url = '/jeewms/mdCusController.do'
            BianMa = self.fk.random_number(digits=5)
            zhongWenQch = f"刘{self.fk.name()}"

            data = {
                "doAdd": "",
                "xingYeFenLei": "wwp",
                "keHuBianMa": BianMa,
                "keHuShuXing": "10",
                "keHuZhuangTai": "5",
                "zhongWenQch": zhongWenQch,
                "zhuJiMa": "",
                "yingYeZhiZhao": "",
                "diZhi": "北京",
                "zhuLianXiRen": "刘大豆",
                "dianHua": "",
                "shouJi": "13623679867",
            }

            # 发送请求
            logging.info(f"请求参数: {data}")
            res = self.ak.http(case_method='post', test_url=url, data=data)
            info = res.text
            logging.info(f"响应结果: {info}")

            # 验证响应
            with allure.step("验证响应消息"):
                assume("客户添加成功" in info, f"响应校验失败: 预期包含'客户添加成功', 实际 '{info}'")

            # 保存数据供后续测试使用
            TestTree.khbianma = BianMa

            # 验证数据库
            with allure.step("验证数据库记录"):
                result = self.db.executeall(f"SELECT zhong_wen_qch FROM md_cus WHERE ke_hu_bian_ma = '{BianMa}'")
                assume(result and zhongWenQch in result[0][0],
                       f"数据库校验失败: 预期客户名称 '{zhongWenQch}', 实际 '{result}'")

        except Exception as e:
            logging.error(f"测试失败: {str(e)}")
            raise
        finally:
            # 确保即使测试失败也恢复数据
            try:
                self._restore_tables()
            except Exception as e:
                logging.error(f"数据恢复失败: {str(e)}")

    @allure.feature("01.添加客户-添加商品-其他入库")
    @pytest.mark.storage
    @pytest.mark.wms_all
    @pytest.mark.order(2)
    def test_addproduct(self):
        """测试添加商品"""
        try:
            # 备份表数据
            self._backup_tables()

            # 检查前置条件
            if not TestTree.khbianma:
                pytest.fail("前置条件失败: 未获取到客户编码")

            # 准备测试数据
            url = '/jeewms/mdGoodsController.do'
            shpBianMa = self.fk.random_number(digits=5)
            shpMingCheng = f"{self.fk.random_number(digits=1)}芒果"

            data = {
                "doAdd": "",
                "id": "",
                "suoShuKeHu": TestTree.khbianma,
                "cfWenCeng": "常温",
                "chpShuXing": "整体计重",
                "gaoDanPin": "12",
                "shpBianMa": shpBianMa,
                "shpMingCheng": shpMingCheng,
                "shlDanWei": "北京",
                "jfShpLei": "10",
                "chlKongZhi": "N",
                "chlShl": "1",
                "minStock": "400"
            }

            # 发送请求
            logging.info(f"请求参数: {data}")
            res = self.ak.http(case_method='post', test_url=url, data=data)
            info = res.text
            logging.info(f"响应结果: {info}")

            # 验证响应
            with allure.step("验证响应消息"):
                assume("商品信息添加成功" in info, f"响应校验失败: 预期包含'商品信息添加成功', 实际 '{info}'")

            # 保存数据供后续测试使用
            TestTree.shpbianma = shpBianMa

            # 验证数据库
            with allure.step("验证数据库记录"):
                result = self.db.executeall(f"SELECT shp_ming_cheng FROM md_goods WHERE shp_bian_ma = '{shpBianMa}'")
                assume(result and shpMingCheng in result[0][0],
                       f"数据库校验失败: 预期商品名称 '{shpMingCheng}', 实际 '{result}'")

        except Exception as e:
            logging.error(f"测试失败: {str(e)}")
            raise
        finally:
            # 确保即使测试失败也恢复数据
            try:
                self._restore_tables()
            except Exception as e:
                logging.error(f"数据恢复失败: {str(e)}")

    @allure.feature("01.添加客户-添加商品-其他入库")
    @pytest.mark.storage
    @pytest.mark.wms_all
    @pytest.mark.order(3)
    def test_Storage(self):
        """测试其他入库"""
        try:
            # 备份表数据
            self._backup_tables()

            # 检查前置条件
            if not all([TestTree.khbianma, TestTree.shpbianma]):
                pytest.fail("前置条件失败: 未获取到客户编码或商品编码")

            # 准备测试数据
            url = '/jeewms/wmImNoticeHController.do'
            data = {
                "doAdd": "",
                "cuscodeh": "",
                "supCode": "",
                "cusCode": TestTree.khbianma,
                "imData": "",
                "imCusCode": "",
                "imCarNo": "",
                "imCarDri": "",
                "supName": "蜜雪冰城",
                "areaCode": "A库区",
                "storeCode": "345",
                "orderTypeCode": "09",
                "wmImNoticeIList[0].goodsCode": TestTree.shpbianma,
                "wmImNoticeIList[0].goodsCount": "",
                "wmImNoticeIList[0].binPlan": "",
                "wmImNoticeIList[0].binPre": "N"
            }

            # 发送请求
            logging.info(f"请求参数: {data}")
            res = self.ak.http(case_method='post', test_url=url, data=data)
            info = res.text
            logging.info(f"响应结果: {info}")

            # 验证响应
            with allure.step("验证响应消息"):
                assume("进货通知添加成功" in info, f"响应校验失败: 预期包含'进货通知添加成功', 实际 '{info}'")

            # 验证数据库
            with allure.step("验证数据库记录"):
                result = self.db.executeall(
                    f"SELECT sup_name FROM wm_im_notice_h WHERE cus_code = '{TestTree.khbianma}'")
                assume(result and "蜜雪冰城" in result[0][0],
                       f"数据库校验失败: 预期供应商 '蜜雪冰城', 实际 '{result}'")

        except Exception as e:
            logging.error(f"测试失败: {str(e)}")
            raise
        finally:
            # 确保即使测试失败也恢复数据
            try:
                self._restore_tables()
            except Exception as e:
                logging.error(f"数据恢复失败: {str(e)}")