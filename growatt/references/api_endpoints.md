# 后台 API 端点清单（en.growatt.com/admin，2026-12-01 自动提取）

调用方式：`POST https://<lang>.growatt.com/api.php<path>`，JSON body，请求头 `token`。各语言站后台同构，只是域名和 token 不同。
通用 CRUD 后缀：`/index`（列表，body page/limit，多数忽略筛选返回全量）、`/info`（详情 body id）、`/save`、`/del`、`/set_sort`、`/set_status`（开关）。只读用 index/info，本 skill 不做写操作。

唯一端点 306 个，前缀 57 组。

## 路由（侧栏页面 → chunk）

| 路由 path | name | 后台标题 | chunk |
|---|---|---|---|
| `index` | stateIndex | 统计 | chunk-5bc7c65a |
| `index` | Banner | banner | chunk-6dae0f04 |
| `index` | Index | banner | chunk-2d2c3060 |
| `solutions` | siteSolutions | Solutions | chunk-e53397ee |
| `support` | Support | Support | chunk-39ba914a |
| `datas` | Datas | Datas | chunk-594b709c |
| `module1` | Module1 | module-1 | chunk-4e1adf88 |
| `module2` | Module2 | module-2 | chunk-1774707a |
| `module3` | Module3 | module-3 | chunk-7531fa99 |
| `module4` | Module4 | module-4 | chunk-08d525a4 |
| `module5` | Module5 | module-5 | chunk-4e9f8564 |
| `module6` | Module6 | module-6 | chunk-44818a32 |
| `module1` | AModule1 | module-1 | chunk-4d842637 |
| `module2` | AModule2 | module-2 | chunk-26ef7297 |
| `module3` | AModule3 | module-3 | chunk-51bb4ac8 |
| `module4` | AModule4 | module-4 | chunk-d920a1d6 |
| `module5` | AModule5 | module-5 | chunk-5367b57d |
| `module6` | AModule6 | module-6 | chunk-2a5ce40e |
| `module1` | BModule1 | module-1 | chunk-6fa1cd04 |
| `module2` | BModule2 | module-2 | chunk-d9952592 |
| `module3` | BModule3 | module-3 | chunk-6211ef68 |
| `module4` | BModule4 | module-4 | chunk-2bcb3d1a |
| `caseSort` | CaseSort | 分类 | chunk-22f84f00 |
| `caseList` | CaseList | 案例列表 | chunk-1eae57a6 |
| `stagnation` | Stagnation | 地址 | chunk-ec0db44c |
| `message` | Message | 留言 | chunk-aab74692 |
| `info` | contactInfo | 信息设置 | chunk-2d848b4a |
| `dMessage` | distributorMessage | 信息设置 | chunk-e94327ce |
| `dSort` | DSort | 地区 | chunk-12df4a38 |
| `list` | Distributor | 经销商列表 | chunk-2772691c |
| `dMessage` | FinancialMessage | 信息设置 | chunk-6dd72f46 |
| `dSort` | financialDSort | 地区 | chunk-b5236c8e |
| `list` | FinancialSupplier | 供应商列表 | chunk-2394253e |
| `serviceSort` | ServiceSort | 分类 | chunk-5c7692df |
| `list` | ServiceList | 服务网点列表 | chunk-595720ac |
| `downloadSort` | DownloadSort | 分类 | chunk-779ff884 |
| `list` | DownloadList | 文件列表 | chunk-22be176b |
| `faqSort` | FaqSort | 分类 | chunk-1afcfd91 |
| `list` | FaqList | 问答列表 | chunk-36471d8d |
| `jobInfo` | JobInfo | 信息设置 | chunk-938622d8 |
| `list` | JobList | 招聘职位列表 | chunk-2db25d12 |
| `newsSort` | NewsSort | 分类 | chunk-72831819 |
| `list` | NewsList | 新闻列表 | chunk-7e7014e2 |
| `reportSort` | ReportSort | 分类 | chunk-eea68c00 |
| `list` | ReportList | 列表 | chunk-7efce148 |
| `index` | Privacy | Privacy | chunk-32aed038 |
| `class` | Classification | 产品分类 | chunk-ef91520e |
| `class` | solutionClassification | 分类 | chunk-c056c684 |
| `index` | Solutions | 解决方案 | chunk-69e8bd9c |
| `index` | infoSupport | 信息设置 | chunk-0cb81678 |
| `list` | SupportList | 模块管理 | chunk-648c95a9 |
| `index` | Training | 信息设置 | chunk-11bda2ee |
| `sort` | TrainingSort | 分类 | chunk-6556e2ba |
| `list` | TrainingList | 数据管理 | chunk-620cb225 |
| `index` | investorNav | 栏目设置 | chunk-765667e4 |
| `sort` | corporateSort | 分类 | chunk-3f8e125c |
| `list` | corporateList | 数据管理 | chunk-17dd9c2c |
| `items` | items | 描述管理 | chunk-e75d1c78 |
| `sort` | corporateSort | 分类 | chunk-15ba2791 |
| `list` | financialList | 数据管理 | chunk-1ec3cb0f |
| `notice` | noticeList | 公告及通函 | chunk-78eb4b3e |
| `prospectus` | Prospectus | 招股书 | chunk-5bfdad50 |
| `enquiries` | enquiries | 投资者查询 | chunk-37129509 |
| `index` | Warranty | Warranty | chunk-5ea1ede4 |
| `classification` | brochuresClassification | 分类 | chunk-c8d261ce |
| `list` | Brochures | brochures文件管理 | chunk-82ccbe98 |
| `classification` | webinarsClassification | 分类 | chunk-789b96d8 |
| `list` | webinarsVideoList | webinars视频管理 | chunk-3a532134 |
| `paper` | Paper | White Paper | chunk-5ba0edd2 |
| `sort` | VideoSort | 分类 | chunk-684ef2b4 |
| `list` | VideoList | 视频列表 | chunk-63377e69 |
| `info` | roadshowInfo | 信息设置 | chunk-fcfa3170 |
| `classification` | RoadClassification | 分类 | chunk-4e39c2e5 |
| `fileList` | RoadshowFileList | 路演文件 | chunk-2f9f8110 |
| `index` | Subscribe | 订阅 | chunk-04aa3940 |
| `member` | Member | 会员管理 | chunk-ee838f7e |
| `examRecord` | Record | 考试记录 | chunk-56cab388 |
| `question` | Question | 题库管理 | chunk-2e3e949e |
| `material` | Material | 学习资料 | chunk-32a3a6c2 |
| `index` | Navigation | 网站导航 | chunk-00575f2e |
| `index` | Footer | 网站底部管理 | chunk-7120ecad |
| `index` | Admin | 管理员列表 | chunk-b9f63e2e |
| `permission` | Role | 角色管理 | chunk-18b0b8f0 |
| `menu` | Menu | 菜单管理 | chunk-464cf6ce |
| `index` | Setting | 网站设置 | chunk-2f4a9982 |

## 端点（按前缀）

### `about_approaches`（2）
```
  /about_approaches/info
  /about_approaches/save
```
### `about_approaches1`（4）
```
  /about_approaches1/del
  /about_approaches1/index
  /about_approaches1/save
  /about_approaches1/set_sort
```
### `about_approaches2`（4）
```
  /about_approaches2/del
  /about_approaches2/index
  /about_approaches2/save
  /about_approaches2/set_sort
```
### `about_approaches5`（4）
```
  /about_approaches5/del
  /about_approaches5/index
  /about_approaches5/save
  /about_approaches5/set_sort
```
### `about_culture`（2）
```
  /about_culture/info
  /about_culture/save
```
### `about_culture4`（3）
```
  /about_culture4/del
  /about_culture4/index
  /about_culture4/save
```
### `about_story`（2）
```
  /about_story/info
  /about_story/save
```
### `about_story2`（5）
```
  /about_story2/del
  /about_story2/index
  /about_story2/info
  /about_story2/save
  /about_story2/set_sort
```
### `about_story4`（4）
```
  /about_story4/del
  /about_story4/index
  /about_story4/save
  /about_story4/set_sort
```
### `about_story6`（4）
```
  /about_story6/del
  /about_story6/index
  /about_story6/save
  /about_story6/set_sort
```
### `admin_role`（5）
```
  /admin_role/del
  /admin_role/index
  /admin_role/info
  /admin_role/save
  /admin_role/set_status
```
### `admin_user`（3）
```
  /admin_user/del
  /admin_user/index
  /admin_user/save
```
### `banner`（4）
```
  /banner/del
  /banner/index
  /banner/save
  /banner/set_sort
```
### `base_config`（5）
```
  /base_config/info
  /base_config/save_base
  /base_config/save_email
  /base_config/save_robots
  /base_config/save_seo
```
### `case_classify`（4）
```
  /case_classify/del
  /case_classify/index
  /case_classify/save
  /case_classify/set_sort
```
### `case_list`（4）
```
  /case_list/del
  /case_list/index
  /case_list/info
  /case_list/save
```
### `community`（43）
```
  /community.brochures_classify/del
  /community.brochures_classify/index
  /community.brochures_classify/save
  /community.brochures_file/del
  /community.brochures_file/index
  /community.brochures_file/info
  /community.brochures_file/save
  /community.paper/del
  /community.paper/index
  /community.paper/info
  /community.paper/save
  /community.roadshow_apply/del
  /community.roadshow_apply/export
  /community.roadshow_apply/index
  /community.roadshow_classify/del
  /community.roadshow_classify/index
  /community.roadshow_classify/save
  /community.roadshow_file/del
  /community.roadshow_file/index
  /community.roadshow_file/save
  /community.roadshow_info/info
  /community.roadshow_info/save
  /community.roadshow_list/del
  /community.roadshow_list/index
  /community.roadshow_list/info
  /community.roadshow_list/save
  /community.roadshow_list/set_sort
  /community.roadshow_list/set_use
  /community.video_classify/del
  /community.video_classify/index
  /community.video_classify/info
  /community.video_classify/save
  /community.video_list/del
  /community.video_list/index
  /community.video_list/info
  /community.video_list/save
  /community.webinars_classify/del
  /community.webinars_classify/index
  /community.webinars_classify/save
  /community.webinars_video/del
  /community.webinars_video/index
  /community.webinars_video/info
  /community.webinars_video/save
```
### `contact_address`（7）
```
  /contact_address/del
  /contact_address/index
  /contact_address/save
  /contact_address/set_company_status
  /contact_address/set_contact_status
  /contact_address/set_default
  /contact_address/set_status
```
### `contact_info`（2）
```
  /contact_info/info
  /contact_info/save
```
### `contact_message`（2）
```
  /contact_message/del
  /contact_message/index
```
### `distributor_area`（4）
```
  /distributor_area/del
  /distributor_area/index
  /distributor_area/save
  /distributor_area/set_sort
```
### `distributor_config`（2）
```
  /distributor_config/info
  /distributor_config/save
```
### `distributor_list`（4）
```
  /distributor_list/Del
  /distributor_list/index
  /distributor_list/save
  /distributor_list/set_sort
```
### `download_classify`（4）
```
  /download_classify/del
  /download_classify/index
  /download_classify/save
  /download_classify/set_sort
```
### `download_file`（3）
```
  /download_file/Del
  /download_file/Save
  /download_file/index
```
### `faq_classify`（4）
```
  /faq_classify/del
  /faq_classify/index
  /faq_classify/save
  /faq_classify/set_sort
```
### `faq_list`（4）
```
  /faq_list/del
  /faq_list/index
  /faq_list/save
  /faq_list/set_sort
```
### `financial_area`（4）
```
  /financial_area/del
  /financial_area/index
  /financial_area/save
  /financial_area/set_sort
```
### `financial_config`（2）
```
  /financial_config/info
  /financial_config/save
```
### `financial_list`（4）
```
  /financial_list/Del
  /financial_list/index
  /financial_list/save
  /financial_list/set_sort
```
### `home`（1）
```
  /home/index
```
### `index_datas`（2）
```
  /index_datas/info
  /index_datas/save
```
### `index_solutions`（4）
```
  /index_solutions/del
  /index_solutions/index
  /index_solutions/save
  /index_solutions/set_sort
```
### `index_support`（4）
```
  /index_support/del
  /index_support/index
  /index_support/save
  /index_support/set_sort
```
### `investor`（36）
```
  /investor.corporate_classify/del
  /investor.corporate_classify/index
  /investor.corporate_classify/save
  /investor.corporate_classify/set_sort
  /investor.corporate_classify/set_status
  /investor.corporate_items/del
  /investor.corporate_items/index
  /investor.corporate_items/save
  /investor.corporate_items/set_sort
  /investor.corporate_items/set_status
  /investor.corporate_list/del
  /investor.corporate_list/index
  /investor.corporate_list/info
  /investor.corporate_list/save
  /investor.corporate_list/set_sort
  /investor.corporate_list/set_status
  /investor.enquiries/info
  /investor.enquiries/save
  /investor.financial_classify/del
  /investor.financial_classify/index
  /investor.financial_classify/save
  /investor.financial_classify/set_sort
  /investor.financial_classify/set_status
  /investor.financial_list/del
  /investor.financial_list/index
  /investor.financial_list/save
  /investor.financial_list/set_sort
  /investor.financial_list/set_status
  /investor.nav/del
  /investor.nav/index
  /investor.nav/info
  /investor.nav/save
  /investor.nav/set_sort
  /investor.nav/set_status
  /investor.prospectus/info
  /investor.prospectus/save
```
### `news_classify`（5）
```
  /news_classify/del
  /news_classify/index
  /news_classify/save
  /news_classify/set_sort
  /news_classify/set_status
```
### `news_list`（3）
```
  /news_list/del
  /news_list/index
  /news_list/save
```
### `page_banner`（2）
```
  /page_banner/info
  /page_banner/save
```
### `page_footer`（5）
```
  /page_footer/index
  /page_footer/link_del
  /page_footer/link_save
  /page_footer/link_sort
  /page_footer/shortcuts_save
```
### `page_nav`（7）
```
  /page_nav/index
  /page_nav/lang_del
  /page_nav/lang_save
  /page_nav/lang_sort
  /page_nav/nav_del
  /page_nav/nav_save
  /page_nav/nav_sort
```
### `page_solution`（19）
```
  /page_solution.classify/del
  /page_solution.classify/index
  /page_solution.classify/info
  /page_solution.classify/save
  /page_solution.classify/set_status
  /page_solution.cluster/del
  /page_solution.cluster/index
  /page_solution.cluster/info
  /page_solution.cluster/save
  /page_solution.cluster/set_status
  /page_solution.cluster2/del
  /page_solution.cluster2/info
  /page_solution.cluster2/save
  /page_solution.cluster2/set_sort
  /page_solution/del
  /page_solution/index
  /page_solution/info
  /page_solution/save
  /page_solution/set_sort
```
### `page_subscribe`（3）
```
  /page_subscribe/del
  /page_subscribe/export
  /page_subscribe/index
```
### `product_group`（5）
```
  /product_group/del
  /product_group/index
  /product_group/save
  /product_group/set_sort
  /product_group/set_status
```
### `product_list`（6）
```
  /product_list/del
  /product_list/index
  /product_list/info
  /product_list/save
  /product_list/set_sort
  /product_list/set_status
```
### `recruit_info`（2）
```
  /recruit_info/info
  /recruit_info/save
```
### `recruit_job`（3）
```
  /recruit_job/del
  /recruit_job/index
  /recruit_job/save
```
### `redirect_url`（3）
```
  /redirect_url/del
  /redirect_url/index
  /redirect_url/save
```
### `report_classify`（4）
```
  /report_classify/del
  /report_classify/index
  /report_classify/save
  /report_classify/set_sort
```
### `report_list`（3）
```
  /report_list/del
  /report_list/index
  /report_list/save
```
### `service_center_category`（5）
```
  /service_center_category/del
  /service_center_category/index
  /service_center_category/info
  /service_center_category/save
  /service_center_category/set_sort
```
### `service_center_info`（6）
```
  /service_center_info/del
  /service_center_info/index
  /service_center_info/info
  /service_center_info/save
  /service_center_info/set_sort
  /service_center_info/set_status
```
### `support_module`（4）
```
  /support_module/del
  /support_module/index
  /support_module/save
  /support_module/set_sort
```
### `system_config`（8）
```
  /system_config/footer_contact_save
  /system_config/footer_instagram_save
  /system_config/pp_info
  /system_config/pp_save
  /system_config/support_info
  /system_config/support_save
  /system_config/training_info
  /system_config/training_save
```
### `system_menu`（4）
```
  /system_menu/del
  /system_menu/index
  /system_menu/info
  /system_menu/save
```
### `training_classify`（4）
```
  /training_classify/del
  /training_classify/index
  /training_classify/save
  /training_classify/set_sort
```
### `training_main`（5）
```
  /training_main/del
  /training_main/index
  /training_main/info
  /training_main/save
  /training_main/set_sort
```
### `warranty`（5）
```
  /warranty/del
  /warranty/index
  /warranty/info
  /warranty/save
  /warranty/set_sort
```
