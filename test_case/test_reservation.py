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
            # 初始化工具类
            self.ak = ApiKey()
            self.db = PyMySql()
        except Exception as e:
            logging.error(f"初始化失败: {str(e)}")
            raise

    def teardown_method(self):
        logging.info('测试执行后')
        try:
            if hasattr(self, 'db'):
                self.db.close()
        except Exception as e:
            logging.error(f"关闭数据库连接时出错: {str(e)}")

    def backup_table(self, table_name):
        """备份表数据"""
        backup_name = f"{table_name}_backup"
        try:
            self.db.executeall(f"CREATE TABLE {backup_name} SELECT * FROM {table_name}")
            logging.info(f"成功备份表 {table_name} 到 {backup_name}")
        except Exception as e:
            logging.error(f"备份表 {table_name} 失败: {str(e)}")
            raise

    def restore_table(self, table_name):
        """恢复表数据"""
        backup_name = f"{table_name}_backup"
        try:
            self.db.executeall(f"TRUNCATE TABLE {table_name}")
            self.db.executeall(f"INSERT INTO {table_name} SELECT * FROM {backup_name}")
            logging.info(f"成功从 {backup_name} 恢复表 {table_name}")
        except Exception as e:
            logging.error(f"恢复表 {table_name} 失败: {str(e)}")
            raise
        finally:
            try:
                self.db.executeall(f"DROP TABLE IF EXISTS {backup_name}")
                logging.info(f"成功删除备份表 {backup_name}")
            except Exception as e:
                logging.error(f"删除备份表 {backup_name} 失败: {str(e)}")

    @allure.feature("添加企业属性")
    @pytest.mark.reservation
    @pytest.mark.wms_all
    def test_enterprise_case(self):
        table_name = "ba_com_type"
        try:
            logging.info("开始测试添加企业属性")
            self.backup_table(table_name)

            url = '/jeewms/cgFormBuildController.do?saveOrUpdate'
            roleName = {
                'saveOrUpdate': '',
                'tableName': 'ba_com_type',
                'com_type_code': '456',
                'com_type_name': '456',
            }

            try:
                res = self.ak.http(case_method='post', test_url=url, data=roleName)
                res.raise_for_status()  # 检查HTTP请求是否成功
            except Exception as e:
                logging.error(f"HTTP请求失败: {str(e)}")
                raise

            with allure.step("接口返回信息校验及打印"):
                try:
                    info = res.json()
                    logging.info(f"接口返回信息: {info}")

                    msg = info.get('msg', '')
                    com_type_code = info.get('obj', {}).get('com_type_code', '')

                    assume(msg == '业务提交成功', f"预期消息'业务提交成功', 实际得到'{msg}'")

                    if com_type_code:
                        sql = f"SELECT create_name FROM ba_com_type WHERE com_type_code = '{com_type_code}'"
                        db_info = self.db.executeall(sql)
                        logging.info(f"数据库查询结果: {db_info}")

                        if db_info:
                            assume(db_info[0][0] == '管理员',
                                   f"预期创建者'管理员', 实际得到'{db_info[0][0]}'")
                        else:
                            assume(False, "数据库查询未返回结果")
                    else:
                        assume(False, "响应中未找到com_type_code")

                except ValueError as e:
                    logging.error(f"JSON解析失败: {str(e)}")
                    assume(False, f"JSON解析失败: {str(e)}")
                except Exception as e:
                    logging.error(f"校验过程中发生错误: {str(e)}")
                    assume(False, f"校验过程中发生错误: {str(e)}")

        except Exception as e:
            logging.error(f"测试用例执行失败: {str(e)}")
            raise
        finally:
            try:
                self.restore_table(table_name)
            except Exception as e:
                logging.error(f"恢复表数据时出错: {str(e)}")

    @allure.feature("添加客户")
    @pytest.mark.reservation
    @pytest.mark.wms_all
    def test_add_customer(self):
        table_name = "md_cus"
        try:
            logging.info("开始测试添加客户")
            self.backup_table(table_name)

            url = '/jeewms/mdCusController.do'
            roleName = {
                'doAdd': '',
                'id': '1001',
                'xingYeFenLei': '止戈的属性',
                'keHuShuXing': '10',
                'keHuZhuangTai': '5',
                'zhongWenQch': '止戈1',
                'diZhi': '止戈1的地址',
                'zhuLianXiRen': '止戈',
                'shouJi': '13135960767',
            }

            try:
                res = self.ak.http(case_method='post', test_url=url, data=roleName)
                res.raise_for_status()
            except Exception as e:
                logging.error(f"HTTP请求失败: {str(e)}")
                raise

            with allure.step("接口返回信息校验及打印"):
                try:
                    info = res.json()
                    logging.info(f"接口返回信息: {info}")

                    phone = self.db.executeall("SELECT shou_ji FROM md_cus WHERE zhu_lian_xi_ren = '止戈'")
                    logging.info(f"数据库查询结果: {phone}")

                    if phone:
                        assume(phone[0][0] == '13135960767',
                               f"预期电话'13135960767', 实际得到'{phone[0][0]}'")
                    else:
                        assume(False, "数据库查询未返回结果")

                except ValueError as e:
                    logging.error(f"JSON解析失败: {str(e)}")
                    assume(False, f"JSON解析失败: {str(e)}")
                except Exception as e:
                    logging.error(f"校验过程中发生错误: {str(e)}")
                    assume(False, f"校验过程中发生错误: {str(e)}")

        except Exception as e:
            logging.error(f"测试用例执行失败: {str(e)}")
            raise
        finally:
            try:
                self.restore_table(table_name)
            except Exception as e:
                logging.error(f"恢复表数据时出错: {str(e)}")

    @allure.feature("添加商品")
    @pytest.mark.reservation
    @pytest.mark.wms_all
    def test_add_goods(self):
        table_name = "md_goods"
        try:
            logging.info("开始测试添加商品")
            self.backup_table(table_name)

            url = '/jeewms/mdGoodsController.do'
            roleName = {
                'doAdd': '',
                'suoShuKeHu': '1001',
                'cfWenCeng': '冷藏',
                'chpShuXing': '日用',
                'gaoDanPin': '123',
                'shpBianMa': '123123',
                'shpMingCheng': '止戈的商品',
                'shlDanWei': '件',
                'jfShpLei': '10',
                'chlKongZhi': 'N',
                'chlShl': '1',
            }

            try:
                res = self.ak.http(case_method='post', test_url=url, data=roleName)
                res.raise_for_status()
            except Exception as e:
                logging.error(f"HTTP请求失败: {str(e)}")
                raise

            with allure.step("接口返回信息校验及打印"):
                try:
                    info = res.json()
                    logging.info(f"接口返回信息: {info}")

                    goods = self.db.executeall("SELECT shp_bian_ma FROM md_goods WHERE shp_ming_cheng = '止戈的商品'")
                    logging.info(f"数据库查询结果: {goods}")

                    if goods:
                        assume(goods[0][0] == "123123",
                               f"预期商品编码'123123', 实际得到'{goods[0][0]}'")
                    else:
                        assume(False, "数据库查询未返回结果")

                except ValueError as e:
                    logging.error(f"JSON解析失败: {str(e)}")
                    assume(False, f"JSON解析失败: {str(e)}")
                except Exception as e:
                    logging.error(f"校验过程中发生错误: {str(e)}")
                    assume(False, f"校验过程中发生错误: {str(e)}")

        except Exception as e:
            logging.error(f"测试用例执行失败: {str(e)}")
            raise
        finally:
            try:
                self.restore_table(table_name)
            except Exception as e:
                logging.error(f"恢复表数据时出错: {str(e)}")

    @allure.feature("预约进货")
    @pytest.mark.reservation
    @pytest.mark.wms_all
    def test_reservation(self):
        try:
            logging.info("开始测试预约进货")
            # 注意：这个测试用例没有备份和恢复表的操作，可能需要添加

            url = '/jeewms/wmImNoticeHController.do'
            roleName = {
                'doAdd': '',
                'cusCode': '1001',
                'imData': '2025-07-02 17:04:40',
                'imCusCode': '123123',
                'supName': '止戈文化有限公司',
                'orderTypeCode': '04',
                'wmImNoticeIList[0].goodsCode': '123123-止戈的商品-件',
                'wmImNoticeIList[0].binPre': 'N',
            }

            try:
                res = self.ak.http(case_method='post', test_url=url, data=roleName)
                res.raise_for_status()
            except Exception as e:
                logging.error(f"HTTP请求失败: {str(e)}")
                raise

            with allure.step("接口返回信息校验及打印"):
                try:
                    info = res.json()
                    logging.info(f"接口返回信息: {info}")
                    # 这里可以添加更多的校验逻辑

                except ValueError as e:
                    logging.error(f"JSON解析失败: {str(e)}")
                    assume(False, f"JSON解析失败: {str(e)}")
                except Exception as e:
                    logging.error(f"校验过程中发生错误: {str(e)}")
                    assume(False, f"校验过程中发生错误: {str(e)}")

        except Exception as e:
            logging.error(f"测试用例执行失败: {str(e)}")
            raise