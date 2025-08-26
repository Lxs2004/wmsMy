import allure
import pytest
import os
import sys
import logging
from pytest_assume.plugin import assume
from utils.mysql_util import PyMySql
from utils.log_util import setup_logger
from api_key.apikey import ApiKey

# 初始化日志
logg, log_file = setup_logger()

@allure.epic("接口测试")
class TestTree:
    Code = None
    Company = None
    Cangk_name = None

    def setup_method(self):
        """每个测试方法前的初始化"""
        try:
            logging.info('===== 测试方法开始 =====')
            self.db = PyMySql()
        except Exception as e:
            logging.error(f"数据库初始化失败: {str(e)}")
            raise  # 重新抛出异常，让 pytest 标记为失败

    def teardown_method(self):
        """每个测试方法后的清理"""
        try:
            if hasattr(self, 'db'):
                self.db.close()
            logging.info('===== 测试方法结束 =====')
        except Exception as e:
            logging.error(f"数据库清理失败: {str(e)}")
            raise

    def _backup_tables(self):
        """备份关键表"""
        try:
            self.db.exec("CREATE TABLE IF NOT EXISTS md_cus_back AS SELECT * FROM md_cus")
            self.db.exec("CREATE TABLE IF NOT EXISTS ba_store_back AS SELECT * FROM ba_store")
            self.db.exec("CREATE TABLE IF NOT EXISTS md_bin_back AS SELECT * FROM md_bin")
        except Exception as e:
            logging.error(f"表备份失败: {str(e)}")
            raise

    def _restore_tables(self):
        """恢复关键表并清理备份"""
        try:
            # 清空目标表
            self.db.exec("TRUNCATE TABLE md_cus")
            self.db.exec("TRUNCATE TABLE ba_store")
            self.db.exec("TRUNCATE TABLE md_bin")

            # 恢复数据
            self.db.exec("INSERT INTO md_cus SELECT * FROM md_cus_back")
            self.db.exec("INSERT INTO ba_store SELECT * FROM ba_store_back")
            self.db.exec("INSERT INTO md_bin SELECT * FROM md_bin_back")

            # 删除备份表
            self.db.exec("DROP TABLE IF EXISTS md_cus_back")
            self.db.exec("DROP TABLE IF EXISTS ba_store_back")
            self.db.exec("DROP TABLE IF EXISTS md_bin_back")
        except Exception as e:
            logging.error(f"表恢复失败: {str(e)}")
            raise

    @allure.feature("01.添加客户")
    @allure.story("02.一般场景")
    @pytest.mark.add_location
    @pytest.mark.wms_all
    def test_add_customer(self):
        """测试添加客户"""
        try:
            # 备份表数据
            self._backup_tables()

            ak = ApiKey()
            url = '/jeewms/mdCusController.do?doAdd'
            roleName = {
                'xingYeFenLei': 'QY_SX_001',
                'keHuBianMa': 'zbn',
                'keHuShuXing': '10',
                'keHuZhuangTai': '10',
                'zhongWenQch': 'zbn有限公司',
                'zhuJiMa': '123',
                'yingYeZhiZhao': '456',
                'diZhi': '南口南大街',
                'zhuLianXiRen': '李四',
                'shouJi': '987654321',
                'emaildiZhi': '26111117@qq.com',
                'zhuLianXiRen1': '15995175335',
                'dianHua1': '15995175335'
            }

            # 发送请求
            res = ak.http(case_method='post', test_url=url, data=roleName)
            info = res.text
            logging.info(f"添加客户响应: {info}")

            # 验证响应
            with allure.step("验证响应内容"):
                assume('客户添加成功' in info, f"响应校验失败: 预期包含'客户添加成功', 实际 '{info}'")
                assume('true' in info, f"响应校验失败: 预期包含'true', 实际 '{info}'")

            # 验证数据库
            with allure.step("验证数据库记录"):
                code = self.db.executeall("SELECT ke_hu_bian_ma FROM md_cus WHERE ke_hu_bian_ma LIKE '%zbn%'")
                assume(code and code[0][0] == 'zbn', f"数据库校验失败: 预期客户编码'zbn', 实际 '{code}'")
                TestTree.Code = code[0][0]

                company = self.db.executeall("SELECT zhong_wen_qch FROM md_cus WHERE ke_hu_bian_ma LIKE '%zbn%'")
                assume(company and company[0][0] == 'zbn有限公司', f"数据库校验失败: 预期公司名'zbn有限公司', 实际 '{company}'")
                TestTree.Company = company[0][0]

        except Exception as e:
            logging.error(f"测试失败: {str(e)}")
            raise  # 重新抛出异常，让 pytest 记录失败
        finally:
            # 确保即使测试失败也恢复数据
            try:
                self._restore_tables()
            except Exception as e:
                logging.error(f"数据恢复失败: {str(e)}")

    @allure.feature("01.添加仓库")
    @allure.story("02.一般场景")
    @pytest.mark.add_location
    @pytest.mark.wms_all
    def test_add_warehouse(self):
        """测试添加仓库"""
        try:
            # 备份表数据
            self._backup_tables()

            # 确保前置条件
            if not TestTree.Code:
                pytest.fail("前置条件失败: 客户未添加")

            ak = ApiKey()
            url = '/jeewms/cgFormBuildController.do?saveOrUpdate'
            roleName = {
                'tableName': 'ba_store',
                'store_code': 'lll',
                'store_name': 'lll',
                'store_text': '日用'
            }

            # 发送请求
            res = ak.http(case_method='post', test_url=url, data=roleName)
            info = res.text
            logging.info(f"添加仓库响应: {info}")

            # 验证响应
            with allure.step("验证响应内容"):
                assume('业务提交成功' in info, f"响应校验失败: 预期包含'业务提交成功', 实际 '{info}'")
                assume('true' in info, f"响应校验失败: 预期包含'true', 实际 '{info}'")

            # 验证数据库
            with allure.step("验证数据库记录"):
                name = self.db.executeall("SELECT store_name FROM ba_store WHERE store_code = 'lll'")
                assume(name and name[0][0] == 'lll', f"数据库校验失败: 预期仓库名'lll', 实际 '{name}'")
                TestTree.Cangk_name = name[0][0]

                count = self.db.executeall("SELECT COUNT(1) FROM ba_store WHERE store_name = 'lll'")
                assume(count and count[0][0] == 1, f"数据库校验失败: 预期1条记录, 实际 '{count}'")

        except Exception as e:
            logging.error(f"测试失败: {str(e)}")
            raise
        finally:
            # 确保即使测试失败也恢复数据
            try:
                self._restore_tables()
            except Exception as e:
                logging.error(f"数据恢复失败: {str(e)}")

    @allure.feature("01.录入储位")
    @allure.story("02.一般场景")
    @pytest.mark.add_location
    @pytest.mark.wms_all
    def test_add_chunwei(self):
        """测试录入储位"""
        try:
            # 备份表数据
            self._backup_tables()

            # 确保前置条件
            if not all([TestTree.Code, TestTree.Cangk_name]):
                pytest.fail("前置条件失败: 客户或仓库未添加")

            ak = ApiKey()
            url = '/jeewms/mdBinController.do?doAdd'
            roleName = {
                'binStore': TestTree.Cangk_name,
                'suoShuKeHu': TestTree.Code,
                'kuWeiBianMa': '258',
                'kuWeiTiaoMa': '852',
                'kuWeiLeiXing': '良品区',
                'kuWeiShuXing': '恒温',
                'shangJiaCiXu': '159',
                'quHuoCiXu': '951',
                'tingYong': 'N'
            }

            # 发送请求
            res = ak.http(case_method='post', test_url=url, data=roleName)
            info = res.text
            logging.info(f"录入储位响应: {info}")

            # 验证响应
            with allure.step("验证响应内容"):
                assume('仓位定义添加成功' in info, f"响应校验失败: 预期包含'仓位定义添加成功', 实际 '{info}'")
                assume('true' in info, f"响应校验失败: 预期包含'true', 实际 '{info}'")

            # 验证数据库
            with allure.step("验证数据库记录"):
                bian = self.db.executeall("SELECT ku_wei_bian_ma FROM md_bin WHERE suo_shu_ke_hu = 'zbn'")
                assume(bian and bian[0][0] == '258', f"数据库校验失败: 预期储位编码'258', 实际 '{bian}'")

                count = self.db.executeall("SELECT COUNT(1) FROM md_bin WHERE suo_shu_ke_hu = 'zbn'")
                assume(count and count[0][0] == 1, f"数据库校验失败: 预期1条记录, 实际 '{count}'")

        except Exception as e:
            logging.error(f"测试失败: {str(e)}")
            raise
        finally:
            # 确保即使测试失败也恢复数据
            try:
                self._restore_tables()
            except Exception as e:
                logging.error(f"数据恢复失败: {str(e)}")