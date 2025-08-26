# 接口自动化项目命令手册

## 1. 环境安装
```bash
# 安装依赖包
pip install -r requirements.txt

# 安装测试框架（如果未在requirements中）
pip install pytest requests pytest-html


# 动态切换环境：默认测试环境
pytest --env=test    # 测试环境:使用测试环境跑用例（只跑用例不会生成日志和报告）
pytest --env=dev     # 开发环境：使用开发环境跑用例（只跑用例不会生成日志和报告）
pytest --env=prod    # 生产环境：使用生产环境跑用例（只跑用例不会生成日志和报告）
python run.py   # 直接运行run文件（配置环境命令 内部调用 pytest.main(["--evn=dev"])）
# 直接使用pytest 执行
pytest --env=dev ./test_case # 开发环境
pytest --env=test ./test_case # 测试环境
pytest --env=prod ./test_case # 生产环境



# 只运行标记为smoke的测试
pytest -m smoke


# run.py生成allure报告时：同时运行标记为 'search' 和 'add' 的用例
pytest.main(['-vs', '--alluredir', './temp/report', '-m', 'search or add'])


# 查看帮助
pytest -h
# gitee仓库命令：
git add .
# 提交 
git commit -m 'update'
# 推送
git push
# 拉取
git pull origin main

# 解决冲突
# 查看冲突文件
git status
# 用编辑器打开冲突文件，你会看到类似这样的标记
<<<<<<< HEAD
本地修改的内容
=======
远程修改的内容
>>>>>>> branch-name
# 手动解决冲突
删除 <<<<<<< HEAD, ======= 和 >>>>>>> branch-name 这些标记
# 标记冲突已解决
git add 冲突的文件名
# 完成合并
git commit -m '冲突已解决,请推送'
git push



# pytest常用的装饰器和标记
# @pytest.fixture用于测试用例执行之前或之后进行一些设置和清理工作
# @pytest.mark.skip(reason='因为坏了')用于跳过某个测试用例,reason参数非必填用于解释为什么跳过该用例
# @pytest.mark.skipif(sys.version_info < (3, 8), reason="需要python版本3.8+") sys是Python的标准库模块用于获取当前python的版本
# @pytest.mark.xfail作用是该用例预期为失败但是执行成功的话报告会显示XPASS要是失败的话显示XFAIL
# @pytest.mark.usefixtures("login")用于在测试类或测试函数上应用一个或多个夹具。它可以让你在不直接传入夹具参数的情况下使用夹具
# @pytest.mark.smoke用于为测试函数添加自定义标记 pytest -m smoke终端这么写就只运行smoke标签的用例
# @pytest.mark.timeout(0.1)用于该用例超过设定的时间就会执行失败
# @pytest.mark.filterwarnings("ignore::DeprecationWarning")用户忽略警告的
# @pytest.mark.tryfirst将夹具放在所有其他夹具之前执行@pytest.mark.trylast将夹具放在所有其他夹具之后执行
# @pytest.mark.run(order=2)用于设置用例的执行顺序
# @pytest.mark.dependency()用于定义测试之间的依赖关系。如果某个测试失败，则依赖于它的测试将被跳过  @pytest.mark.dependency(depends=["test_01"])
# @allure.feature('用例的所属模块')
# @allure.story('实现登录的操作行为')
# @allure.severity(allure.severity_level.NORMAL) 用例的等级 可选值有 blocker（阻塞性，如核心功能无法使用）、critical（严重，如主要功能报错）、normal（一般，常规功能问题 ）、minor（次要，细微功能瑕疵 ）、trivial（ trivial，极微小问题，如 UI 轻微不规整 ）
# @allure.epic('这是测试总说明')
# @allure.title('一个用例标题')
# @allure.testcase('存放系统的地址') 点击链接可直接跳转到对应测试用例管理系统
# @allure.issue('对应的缺陷地址') 用例失败时，直接链接到具体缺陷，便于追踪
# @allure.description('用例的详细描述')
# @allure.step('用例的操作步骤')
# *args 调用时，多余的参数会被 *args 捕获为元组 (1, 2, 3) 或 (10, 20)
# **kwargs 调用时，多余的键值对会被 **kwargs 捕获为字典 {"name": "Alice", "age": 25, ...}

# 夹具的scope参数
# function：每个测试函数调用一次。
# class：每个测试类调用一次。
# module：每个模块调用一次。
# session：整个测试会话调用一次。
# package：每个包调用一次。


