import time
import allure
import pytest
import os
import sys
import random
import logging
from pytest_assume.plugin import assume
from faker import Faker
from utils.mysql_util import PyMySql
from utils.log_util import setup_logger
from api_key.apikey import ApiKey

# 初始化日志
logg, log_file = setup_logger()


@allure.epic("接口测试")
class TestTree:
    # 类变量存储测试数据
    wd_id = None
    wd_create_name = None
    wd_create_date = None
    wd_create_by = None
    wd_sys_company_code = None
    wd_sys_org_code = None

    def setup_method(self):
        """测试方法初始化"""
        try:
            logging.info('===== 测试开始 =====')
            self.db = PyMySql()
            self.faker = Faker('zh_CN')
            self.ak = ApiKey()
        except Exception as e:
            logging.error(f"初始化失败: {str(e)}")
            raise

    def teardown_method(self):
        """测试方法清理"""
        try:
            if hasattr(self, 'db'):
                self.db.close()
            logging.info('===== 测试结束 =====')
        except Exception as e:
            logging.error(f"清理失败: {str(e)}")
            raise

    def _backup_temperature_table(self):
        """备份温度表"""
        try:
            self.db.exec("DROP TABLE IF EXISTS wendu_backup")
            self.db.exec("CREATE TABLE wendu_backup AS SELECT * FROM wm_wendu")
        except Exception as e:
            logging.error(f"备份表失败: {str(e)}")
            raise

    def _restore_temperature_table(self):
        """恢复温度表"""
        try:
            # 先清空目标表
            self.db.exec("TRUNCATE TABLE wm_wendu")

            # 恢复数据
            self.db.exec("""
                         INSERT INTO wm_wendu
                         SELECT *
                         FROM wendu_backup
                         """)

            # 删除备份表
            self.db.exec("DROP TABLE IF EXISTS wendu_backup")
        except Exception as e:
            logging.error(f"恢复表失败: {str(e)}")
            raise

    @allure.feature("温度管理")
    @allure.story("添加温度")
    @pytest.mark.add_temperature
    @pytest.mark.wms_all
    @pytest.mark.order(1)
    def test_add(self):
        """测试添加温度"""
        try:
            # 备份数据
            self._backup_temperature_table()

            # 准备测试数据
            url = '/jeewms/cgFormBuildController.do'
            t = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime())
            name = self.faker.name_male()

            data = {
                "saveOrUpdate": '',
                'wendu_dd': name,
                'wendu_cjsj': t,
                'wendu_zhi': str(random.randint(1, 35)) + '℃',
                'tableName': 'wm_wendu'
            }

            # 发送请求
            logging.info(f"请求参数: {data}")
            res = self.ak.http(case_method='post', test_url=url, data=data)
            info = res.json()
            logging.info(f"响应结果: {info}")

            # 验证响应
            with allure.step("验证响应"):
                msg = info.get('msg', '')
                assume('成功' in msg, f"响应校验失败: 预期包含'成功', 实际 '{msg}'")

            # 保存数据供后续测试使用
            obj = info.get('obj', {})
            TestTree.wd_id = obj.get('id')
            TestTree.wd_create_name = obj.get('create_name')
            TestTree.wd_create_date = obj.get('create_date')
            TestTree.wd_create_by = obj.get('create_by')
            TestTree.wd_sys_company_code = obj.get('sys_company_code')
            TestTree.wd_sys_org_code = obj.get('sys_org_code')

            # 验证数据库
            with allure.step("验证数据库"):
                result = self.db.executeall(
                    f"SELECT COUNT(1) FROM wm_wendu WHERE wendu_dd = '{name}'")
                assume(result and result[0][0] > 0,
                       f"数据库校验失败: 预期至少1条记录, 实际 '{result}'")

        except Exception as e:
            logging.error(f"测试失败: {str(e)}")
            raise
        finally:
            # 确保数据被恢复
            try:
                self._restore_temperature_table()
            except Exception as e:
                logging.error(f"数据恢复失败: {str(e)}")

    @allure.story("编辑温度")
    @pytest.mark.add_temperature
    @pytest.mark.wms_all
    @pytest.mark.order(2)
    def test_edit(self):
        """测试编辑温度"""
        try:
            # 备份数据
            self._backup_temperature_table()

            # 检查前置条件
            if not TestTree.wd_id:
                pytest.fail("前置条件失败: 未获取到温度ID")

            # 准备测试数据
            url = '/jeewms/cgFormBuildController.do'
            t = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime())
            new_name = self.faker.name_male()

            data = {
                "saveOrUpdate": '',
                "id": TestTree.wd_id,
                "create_name": TestTree.wd_create_name,
                "create_by": TestTree.wd_create_by,
                "create_date": "2025-07-03 20:42:48",
                "update_name": "",
                "update_by": "",
                "update_date": "",
                "sys_org_code": TestTree.wd_sys_org_code,
                "sys_company_code": TestTree.wd_sys_company_code,
                "bpm_status": 1,
                "wendu_bz": "",
                'wendu_dd': new_name,
                'wendu_cjsj': t,
                'wendu_zhi': str(random.randint(1, 35)) + '℃',
                'tableName': 'wm_wendu'
            }

            # 发送请求
            logging.info(f"请求参数: {data}")
            res = self.ak.http(case_method='post', test_url=url, data=data)
            info = res.json()
            logging.info(f"响应结果: {info}")

            # 验证响应
            with allure.step("验证响应"):
                msg = info.get('msg', '')
                assume('成功' in msg, f"响应校验失败: 预期包含'成功', 实际 '{msg}'")

            # 验证数据库
            with allure.step("验证数据库"):
                result = self.db.executeall(
                    f"SELECT wendu_dd FROM wm_wendu WHERE id = '{TestTree.wd_id}'")
                assume(result and result[0][0] == new_name,
                       f"数据库校验失败: 预期名称 '{new_name}', 实际 '{result}'")

        except Exception as e:
            logging.error(f"测试失败: {str(e)}")
            raise
        finally:
            # 确保数据被恢复
            try:
                self._restore_temperature_table()
            except Exception as e:
                logging.error(f"数据恢复失败: {str(e)}")

    @allure.story("删除温度")
    @pytest.mark.add_temperature
    @pytest.mark.wms_all
    @pytest.mark.order(3)
    def test_delete(self):
        """测试删除温度"""
        try:
            # 备份数据
            self._backup_temperature_table()

            # 检查前置条件
            if not TestTree.wd_id:
                pytest.fail("前置条件失败: 未获取到温度ID")

            # 准备测试数据
            url = '/jeewms/cgAutoListController.do'
            data = {
                'del': '',
                "configId": 'wm_wendu',
                'id': TestTree.wd_id,
            }

            # 发送请求
            logging.info(f"请求参数: {data}")
            res = self.ak.http(case_method='post', test_url=url, data=data)
            info = res.json()
            logging.info(f"响应结果: {info}")

            # 验证响应
            with allure.step("验证响应"):
                msg = info.get('msg', '')
                assume('删除成功' in msg, f"响应校验失败: 预期包含'删除成功', 实际 '{msg}'")

            # 验证数据库
            with allure.step("验证数据库"):
                result = self.db.executeall(
                    f"SELECT COUNT(1) FROM wm_wendu WHERE id = '{TestTree.wd_id}'")
                assume(result and result[0][0] == 0,
                       f"数据库校验失败: 预期0条记录, 实际 '{result}'")

        except Exception as e:
            logging.error(f"测试失败: {str(e)}")
            raise
        finally:
            # 确保数据被恢复
            try:
                self._restore_temperature_table()
            except Exception as e:
                logging.error(f"数据恢复失败: {str(e)}")