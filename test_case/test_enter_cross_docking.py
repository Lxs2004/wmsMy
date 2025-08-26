import allure
import pytest
import os
import sys
import logging
from pytest_assume.plugin import assume
from utils.read_data_util import read_yaml
from config.constants import DATA_PATH
from utils.mysql_util import PyMySql
from utils.log_util import *
from api_key.apikey import ApiKey
import re
from bs4 import BeautifulSoup


@allure.epic("接口测试")
class TestTree:
    def setup_method(self):
        logging.info('测试执行前')
        try:
            self.db = PyMySql()
        except Exception as e:
            logging.error(f"数据库连接初始化失败: {str(e)}")
            raise

    def teardown_method(self):
        logging.info('测试执行后')
        try:
            if hasattr(self, 'db') and self.db:
                self.db.close()
        except Exception as e:
            logging.error(f"数据库连接关闭时出错: {str(e)}")

    enterprise_name = None
    warehouse_code = None
    keHuBianMa = None
    zhongWenQch = None
    store_code = None
    gysBianMa = None

    @allure.feature("01.企业配置-企业属性-录入企业")
    @allure.story("02.一般场景")
    @pytest.mark.add_ku
    @pytest.mark.wms_all
    @pytest.mark.order(1)
    def test_enter_enterprise(self, env_config):
        ak = None
        try:
            ak = ApiKey()
            url = '/cgFormBuildController.do?saveOrUpdate'
            data = {
                'tableName': 'ba_com_type',
                'com_type_code': 'wwp',
                'com_type_name': 'wwp'
            }

            res = ak.http(case_method='post', test_url=url, data=data, evn=env_config)
            res.raise_for_status()  # 检查HTTP请求是否成功

            with allure.step("接口返回信息校验及打印"):
                logging.info("查询角色信息列表:")
                info = res.json()
                logging.info(info)

                if 'msg' not in info:
                    raise ValueError("响应中缺少'msg'字段")

                print('1111111111111', info['msg'])
                assume('业务提交成功' == info['msg'], f"预期'业务提交成功', 实际'{info['msg']}'")

                if 'obj' not in info or 'com_type_code' not in info['obj']:
                    raise ValueError("响应中缺少企业编码信息")

                record = info['obj']['com_type_code']
                print(record)
                TestTree.enterprise_name = record
                print('**********企业名称***********', TestTree.enterprise_name)

                count = self.db.executeall(
                    f"select count(1) from ba_com_type where com_type_code ='{TestTree.enterprise_name}'")
                if not count or not count[0]:
                    raise ValueError("数据库查询结果异常")

                print(count[0][0])
                assume(count[0][0] == 1, f"数据库中预期1条企业记录, 实际{count[0][0]}条")
                logging.info('断言执行完毕')

        except Exception as e:
            logging.error(f"测试用例执行失败: {str(e)}")
            if hasattr(e, 'response') and hasattr(e.response, 'text'):
                logging.error(f"响应内容: {e.response.text}")
            raise
        finally:
            if ak:
                del ak

    @allure.feature("01.基础资料-客户-录入客户")
    @allure.story("02.一般场景")
    @pytest.mark.add_ku
    @pytest.mark.wms_all
    @pytest.mark.order(2)
    def test_enter_customer(self, env_config):
        ak = None
        try:
            if not TestTree.enterprise_name:
                raise ValueError("前置条件失败: 企业编码未生成")

            ak = ApiKey()
            url = '/mdCusController.do?doAdd'
            data = {
                'xingYeFenLei': TestTree.enterprise_name,
                'keHuBianMa': '123456789',
                'keHuShuXing': '10',
                'keHuZhuangTai': '10',
                'zhongWenQch': '小黑',
                'diZhi': '北京昌平',
                'zhuLianXiRen': '大黑',
                'shouJi': '15900858090'
            }

            res = ak.http(case_method='post', test_url=url, data=data, evn=env_config)
            res.raise_for_status()

            with allure.step("接口返回信息校验及打印"):
                logging.info("查询角色信息列表:")
                info = res.json()
                logging.info(info)

                if 'msg' not in info:
                    raise ValueError("响应中缺少'msg'字段")

                print('2222222', info['msg'])
                assume('客户添加成功' == info['msg'], f"预期'客户添加成功', 实际'{info['msg']}'")

                TestTree.keHuBianMa = data['keHuBianMa']
                print('**********客户编码***********', TestTree.keHuBianMa)

                count = self.db.executeall(f"select count(1) from md_cus where ke_hu_bian_ma ='{data['keHuBianMa']}'")
                if not count or not count[0]:
                    raise ValueError("数据库查询结果异常")

                print(count[0][0])
                assume(count[0][0] == 1, f"数据库中预期1条客户记录, 实际{count[0][0]}条")
                logging.info('断言执行完毕')

        except Exception as e:
            logging.error(f"测试用例执行失败: {str(e)}")
            if hasattr(e, 'response') and hasattr(e.response, 'text'):
                logging.error(f"响应内容: {e.response.text}")
            raise
        finally:
            if ak:
                del ak

    @allure.feature("01.基础资料-供应商-录入供应商")
    @allure.story("02.一般场景")
    @pytest.mark.add_ku
    @pytest.mark.wms_all
    @pytest.mark.order(3)
    def test_enter_supplier(self, env_config):
        ak = None
        try:
            if not TestTree.enterprise_name:
                raise ValueError("前置条件失败: 企业编码未生成")

            ak = ApiKey()
            url = '/mdSupController.do?doAdd'
            data = {
                'xingYeFenLei': TestTree.enterprise_name,
                'gysBianMa': '2186',
                'zhongWenQch': '小刀电动车',
                'zhuLianXiRen': '小黑',
                'shouJi': '15900858090',
            }

            res = ak.http(case_method='post', test_url=url, data=data, evn=env_config)
            res.raise_for_status()

            with allure.step("接口返回信息校验及打印"):
                logging.info("查询角色信息列表:")
                info = res.json()
                logging.info(info)

                if 'msg' not in info:
                    raise ValueError("响应中缺少'msg'字段")

                print('33333333', info['msg'])
                assume('供应商添加成功' == info['msg'], f"预期'供应商添加成功', 实际'{info['msg']}'")

                TestTree.zhongWenQch = data['zhongWenQch']
                TestTree.gysBianMa = data['gysBianMa']
                print('**********供应商名称***********', TestTree.zhongWenQch)
                print('**********供应商编码***********', TestTree.gysBianMa)

                count = self.db.executeall(f"select count(1) from md_sup where gys_bian_ma ='{data['gysBianMa']}'")
                if not count or not count[0]:
                    raise ValueError("数据库查询结果异常")

                print(count[0][0])
                assume(count[0][0] == 1, f"数据库中预期1条供应商记录, 实际{count[0][0]}条")
                logging.info('断言执行完毕')

        except Exception as e:
            logging.error(f"测试用例执行失败: {str(e)}")
            if hasattr(e, 'response') and hasattr(e.response, 'text'):
                logging.error(f"响应内容: {e.response.text}")
            raise
        finally:
            if ak:
                del ak

    @allure.feature("01.储位管理-仓库定义-录入仓库")
    @allure.story("02.一般场景")
    @pytest.mark.add_ku
    @pytest.mark.wms_all
    @pytest.mark.order(4)
    def test_enter_warehouse(self, env_config):
        ak = None
        try:
            ak = ApiKey()
            url = '/cgFormBuildController.do?saveOrUpdate'
            data = {
                'tableName': 'ba_store',
                'store_code': '711',
                'store_name': '711',
            }

            res = ak.http(case_method='post', test_url=url, data=data, evn=env_config)
            res.raise_for_status()

            with allure.step("接口返回信息校验及打印"):
                logging.info("仓库列表:")
                info = res.json()
                logging.info(info)

                if 'msg' not in info:
                    raise ValueError("响应中缺少'msg'字段")

                print('444444', info['msg'])
                assume('业务提交成功' == info['msg'], f"预期'业务提交成功', 实际'{info['msg']}'")

                if 'obj' not in info or 'store_code' not in info['obj']:
                    raise ValueError("响应中缺少仓库编码信息")

                record = info['obj']['store_code']
                print('111111111111111', record)
                TestTree.warehouse_code = record
                TestTree.store_code = data['store_code']
                print('**********仓库编码***********', TestTree.store_code)

                count = self.db.executeall(
                    f"select count(1) from ba_store where store_code ='{TestTree.warehouse_code}'")
                if not count or not count[0]:
                    raise ValueError("数据库查询结果异常")

                print(count[0][0])
                assume(count[0][0] == 1, f"数据库中预期1条仓库记录, 实际{count[0][0]}条")
                logging.info('断言执行完毕')

        except Exception as e:
            logging.error(f"测试用例执行失败: {str(e)}")
            if hasattr(e, 'response') and hasattr(e.response, 'text'):
                logging.error(f"响应内容: {e.response.text}")
            raise
        finally:
            if ak:
                del ak

    @allure.feature("01.越库管理-越库订单-录入越库订单")
    @allure.story("02.一般场景")
    @pytest.mark.add_ku
    @pytest.mark.wms_all
    @pytest.mark.order(5)
    def test_enter_cross_docking(self, env_config):
        ak = None
        try:
            if not all([TestTree.keHuBianMa, TestTree.store_code, TestTree.gysBianMa]):
                raise ValueError("前置条件失败: 缺少必要的编码信息")

            ak = ApiKey()
            url = '/wmImNoticeHController.do?doAdd'
            data = {
                'cusCode': TestTree.keHuBianMa,
                'imData': '2025-07-17 19:47:46',
                'imCusCode': TestTree.gysBianMa,
                'imCarNo': '2187',
                'imCarDri': '2188',
                'supName': TestTree.zhongWenQch,
                'areaCode': 'A库区',
                'storeCode': TestTree.store_code,
                'orderTypeCode': '04',
                'wmImNoticeIList[0].binPre': 'N'
            }

            res = ak.http(case_method='post', test_url=url, data=data, evn=env_config)
            res.raise_for_status()

            with allure.step("接口返回信息校验及打印"):
                logging.info("录入越库订单列表:")
                info = res.json()
                logging.info(info)

                if 'msg' not in info:
                    raise ValueError("响应中缺少'msg'字段")

                print(info)
                print('55555', info['msg'])
                assume('进货通知添加成功' == info['msg'], f"预期'进货通知添加成功', 实际'{info['msg']}'")

                count = self.db.executeall(
                    f"select count(1) from wm_im_notice_h where cus_code ='{TestTree.keHuBianMa}'")
                if not count or not count[0]:
                    raise ValueError("数据库查询结果异常")

                print(count[0][0])
                assume(count[0][0] == 1, f"数据库中预期1条越库订单记录, 实际{count[0][0]}条")
                logging.info('断言执行完毕')

        except Exception as e:
            logging.error(f"测试用例执行失败: {str(e)}")
            if hasattr(e, 'response') and hasattr(e.response, 'text'):
                logging.error(f"响应内容: {e.response.text}")
            raise
        finally:
            if ak:
                del ak

    @pytest.mark.add_ku
    @pytest.mark.wms_all
    @pytest.mark.order(6)
    def test_del(self, env_config):
        """按依赖顺序清理数据：越库订单 → 客户/供应商 → 企业/仓库"""
        try:
            # 1. 清理【越库订单】（依赖客户、供应商、仓库）
            if TestTree.keHuBianMa and TestTree.store_code:
                try:
                    self.db.exec(f"""
                            DELETE FROM wm_im_notice_h 
                            WHERE cus_code = '{TestTree.keHuBianMa}' 
                              AND store_code = '{TestTree.store_code}'
                        """)
                    logging.info(f"清理越库订单成功（客户:{TestTree.keHuBianMa}，仓库:{TestTree.store_code}）")
                except Exception as e:
                    logging.warning(f"清理越库订单时出错: {str(e)}")

            # 2. 清理【客户】（依赖企业）
            if TestTree.keHuBianMa:
                try:
                    self.db.exec(f"""
                            DELETE FROM md_cus 
                            WHERE ke_hu_bian_ma = '{TestTree.keHuBianMa}'
                        """)
                    logging.info(f"清理客户成功（编码:{TestTree.keHuBianMa}）")
                except Exception as e:
                    logging.warning(f"清理客户时出错: {str(e)}")

            # 3. 清理【供应商】（依赖企业）
            if TestTree.gysBianMa:
                try:
                    self.db.exec(f"""
                            DELETE FROM md_sup 
                            WHERE gys_bian_ma = '{TestTree.gysBianMa}'
                        """)
                    logging.info(f"清理供应商成功（编码:{TestTree.gysBianMa}）")
                except Exception as e:
                    logging.warning(f"清理供应商时出错: {str(e)}")

            # 4. 清理【仓库】（主表）
            if TestTree.store_code:
                try:
                    self.db.exec(f"""
                            DELETE FROM ba_store 
                            WHERE store_code = '{TestTree.store_code}'
                        """)
                    logging.info(f"清理仓库成功（编码:{TestTree.store_code}）")
                except Exception as e:
                    logging.warning(f"清理仓库时出错: {str(e)}")

            # 5. 清理【企业】（主表）
            if TestTree.enterprise_name:
                try:
                    self.db.exec(f"""
                            DELETE FROM ba_com_type 
                            WHERE com_type_code = '{TestTree.enterprise_name}'
                        """)
                    logging.info(f"清理企业成功（编码:{TestTree.enterprise_name}）")
                except Exception as e:
                    logging.warning(f"清理企业时出错: {str(e)}")

        except Exception as e:
            logging.error(f"数据清理过程中发生严重错误: {str(e)}")
            raise