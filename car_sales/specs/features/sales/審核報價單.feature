@ignore @command
Feature: 審核報價單

  銷售主管可以審核業務員提交的報價單，核准或退回修改。
  毛利率低於 10% 的報價單會自動被標示為需審核。
  退回次數不限制。

  Background:
    Given 系統毛利率審核門檻設定為 10%
    And 系統中存在以下業務員：
      | name   | employee_id |
      | 王小明 | EMP001      |
    And 系統中存在以下主管：
      | name   | employee_id | role          |
      | 李經理 | MGR001      | sales_manager |
    And 系統中存在以下待審核報價單：
      | quotation_id | salesperson | gross_margin | status    |
      | Q2025001     | EMP001      | 11.46%       | submitted |
      | Q2025002     | EMP001      | 2.13%        | submitted |

  Rule: 主管可審核已提交的報價單
    Example: 核准毛利率正常的報價單
      Given 主管「李經理」已登入
      When 主管審核報價單「Q2025001」（毛利率 11.46%）
      And 點擊「核准」
      Then 報價單狀態應變更為「已核准」
      And 業務員「王小明」應收到核准通知

    Example: 退回毛利率不足的報價單
      Given 主管「李經理」已登入
      When 主管審核報價單「Q2025002」（毛利率 2.13%）
      And 填寫退回原因「利潤不足，請重新議價」
      And 點擊「退回」
      Then 報價單狀態應變更為「已退回」
      And 業務員「王小明」應收到退回通知與退回原因

  Rule: 毛利率低於 10% 的報價單必須送審，不可直接確認
    Example: 低毛利報價單強制送審
      Given 業務員「王小明」已登入
      And 報價單「Q2025002」毛利率為「2.13%」（低於門檻）
      When 業務員嘗試直接點擊「確認訂單」（不送審）
      Then 系統應阻擋並提示「毛利率不足，請先送交主管審核」

  Rule: 退回後業務員可修改並重新提交（次數不限）
    Example: 退回後重新提交
      Given 報價單「Q2025002」狀態為「已退回」
      When 業務員「王小明」修改售價為「950000」
      And 重新提交審核
      Then 報價單狀態應變更為「已提交」
      And 主管可再次審核（無次數限制）
