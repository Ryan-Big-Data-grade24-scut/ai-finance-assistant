<script setup lang="ts">
import { ref } from 'vue'
import wechatExample from '@/assets/import-examples/wechat-demo.xlsx?url'
import alipayExample from '@/assets/import-examples/alipay-demo.csv?url'
import bankExample from '@/assets/import-examples/bank-demo.csv?url'
import orderExample from '@/assets/import-examples/order-demo.csv?url'
import fundExample from '@/assets/import-examples/fund-demo.csv?url'

defineProps<{ uploadDisabled: boolean }>()
defineEmits<{ chooseFile: [] }>()

const sources = [
  {
    name: '微信支付',
    formats: 'XLSX',
    steps: [
      '在微信打开「我 → 服务 → 钱包 → 账单」。在右上角点「常见问题 → 下载账单」。部分版本在账单页直接显示「下载账单」。',
      '选「用于个人对账」，设定想导入的起止日期。按微信提示填写接收邮箱并完成验证。',
      '在电脑上下载附件。收到压缩包时，按微信给出的解压提示取出原始 XLSX，再选择该表格。',
    ],
    example: wechatExample,
    filename: '微信支付_虚构演示账单.xlsx',
    reference: 'https://pay.wechatpay.cn/xdc/weardeviceagreementweb/html/agreement/tenpay_user_privacy',
  },
  {
    name: '支付宝',
    formats: 'CSV、XLSX、含 CSV 的 ZIP',
    steps: [
      '在支付宝打开「我的 → 账单」，点右上角「···」，找「开具交易流水证明」或「账单下载」。',
      '选「用于个人对账」，设定日期范围，按支付宝提示完成申请，并在电脑上下载文件。',
      '直接选择原始 CSV 或 XLSX。含 CSV 的 ZIP 可直接上传，加密时填写平台给出的解压密码。若 ZIP 内是 XLSX，或页面提示加密方式不受支持，请先在电脑上解压，再选择里面的表格。',
    ],
    example: alipayExample,
    filename: '支付宝_虚构演示账单.csv',
    reference: 'https://aipay.alipay.com/article/3316',
  },
  {
    name: '银行卡',
    formats: 'CSV、XLSX',
    steps: [
      '在手机银行或个人网银选中银行卡。储蓄卡找「交易明细」「账户明细」或「流水打印」，信用卡找「账单 → 账单明细」或「已出账单」。',
      '选择查询区间或账单月份。若有下载或发送选项，优先选 CSV 或 XLSX 逐笔明细。',
      '如果只提供 PDF，可将所需记录逐笔录入样例表。保留交易日期及收入、支出两列；也可使用金额和明确的收支方向列。每笔只填对应的收入或支出金额，保存为 CSV 或 XLSX。',
    ],
    example: bankExample,
    filename: '银行卡_虚构演示流水.csv',
  },
  {
    name: '电商订单',
    formats: 'CSV、XLSX',
    steps: [
      '在淘宝、京东或美团打开「我的订单」，按需查看已付款的订单及退款记录。',
      '有导出入口时下载逐笔订单明细。没有导出入口时，可以逐笔录入样例表，保留下单时间、订单号、实付金额、订单状态及商品名称。',
      '按实际扣款核对金额。有退款的订单先核对净实付，手工整理时仅保留仍有实际支出的订单，保存为 CSV 或 XLSX。',
    ],
    example: orderExample,
    filename: '电商订单_虚构演示明细.csv',
  },
  {
    name: '基金、证券与理财',
    formats: 'CSV、XLSX',
    steps: [
      '在基金或券商 App 的交易查询里找「交易确认」「历史成交」或「交割单」。理财产品在产品详情里找逐笔收益明细。',
      '选时间范围，导出逐笔记录。基金保留确认日期、基金代码、确认份额及确认金额；证券保留成交日期、买卖方向、数量及成交金额；理财收益保留日期和收益金额。',
      '优先上传逐笔交易或收益表。若只有 PDF，按对应字段整理为 CSV 或 XLSX。预览时把申购、赎回及证券买卖核对为中性流水，把实际到账收益核对为收入。',
    ],
    example: fundExample,
    filename: '天天基金_虚构演示成交.csv',
  },
]

const source = ref(sources[0])
</script>

<template>
  <details class="import-guide">
    <summary>如何导出并导入账单</summary>
    <div class="source-picker" role="group" aria-label="选择账单来源">
      <button
        v-for="item in sources"
        :key="item.name"
        type="button"
        :aria-pressed="source.name === item.name"
        @click="source = item"
      >{{ item.name }}</button>
    </div>

    <section class="source-guide" :aria-label="source.name + '导出步骤'">
      <p><strong>可上传</strong> {{ source.formats }}</p>
      <ol>
        <li v-for="step in source.steps" :key="step">{{ step }}</li>
      </ol>
      <a v-if="source.reference" :href="source.reference" target="_blank" rel="noopener noreferrer">查看{{ source.name }}官方说明</a>
      <p class="sample">
        <a :href="source.example" :download="source.filename">下载{{ source.name }}虚构样例</a>
        <span>试导入请先新建空账本。<template v-if="!source.reference">当作模板时，请保留表头并替换全部演示行。</template></span>
      </p>
    </section>

    <div class="import-steps">
      <strong>文件准备好后</strong>
      <ol>
        <li>在左上角确认目标账本，选择或拖入一份或多份文件。</li>
        <li>点「预览账单」，核对平台、日期、笔数、金额和解析提示。</li>
        <li>确认导入后，在导入历史里查看新增、重复和失败笔数。</li>
      </ol>
      <p>同一笔消费若同时出现在支付账单和订单明细中，请选一个来源记账，避免重复统计。</p>
      <button type="button" class="choose-file" :disabled="uploadDisabled" @click="$emit('chooseFile')">选择账单文件</button>
    </div>
  </details>
</template>

<style scoped>
.import-guide {
  margin: var(--space-3) 0;
  padding: 12px 14px;
  border: 1px solid var(--book-line);
  border-radius: var(--radius);
  background: var(--book-paper);
  line-height: 1.6;
}
.import-guide summary {
  color: var(--book-forest);
  cursor: pointer;
  font-weight: 650;
}
.import-guide summary:focus-visible {
  outline: 2px solid var(--book-forest);
  outline-offset: 3px;
}
.source-picker {
  display: flex;
  gap: 6px;
  flex-wrap: wrap;
  margin: 12px 0;
}
.source-picker button,
.choose-file {
  padding: 5px 10px;
  border: 1px solid var(--book-line);
  border-radius: 8px;
  background: var(--book-paper);
  color: var(--book-forest);
  cursor: pointer;
}
.source-picker button[aria-pressed=true] {
  border-color: var(--book-forest);
  background: var(--book-sage);
  font-weight: 650;
}
.source-guide,
.import-steps {
  border-top: 1px solid var(--book-line);
  padding-top: 10px;
}
.import-guide ol {
  margin: 6px 0 10px;
  padding-inline-start: 1.5em;
}
.import-guide li + li { margin-top: 4px; }
.import-guide a {
  color: var(--book-forest);
  font-weight: 600;
  text-underline-offset: 2px;
}
.sample {
  display: flex;
  flex-wrap: wrap;
  gap: 4px 12px;
  margin: 8px 0 12px;
}
.sample span,
.import-steps p { color: var(--color-muted); }
.choose-file {
  margin-top: 10px;
  border-color: var(--book-forest);
  background: var(--book-forest);
  color: white;
  font-weight: 650;
}
.choose-file:disabled {
  opacity: .55;
  cursor: not-allowed;
}
</style>
