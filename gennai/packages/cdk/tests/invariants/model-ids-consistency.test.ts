import { BEDROCK_TEXT_MODELS } from '@genai-web/common';
import { describe, expect, test } from 'vitest';
import cdkJson from '../../cdk.json';
import { selfHostingTemplateParams } from '../../env-parameters/self-hosting-template';
import modelPricing from '../../lambda/utils/modelPricing.json';
import { stackInputSchema } from '../../lib/stack-input';

// モデル ID の設定は cdk.json、self-hosting-template.ts、stack-input.ts の既定値の 3 か所にある。
// 中身がずれると、提供終了したモデルが一部の設定だけに残るため、3 か所が一致することを確かめる。
// また、推論を国内（東京・大阪）で処理するため、jp. の推論プロファイルだけを使うことを確かめる。

const stackInputDefaults = stackInputSchema.parse({
  account: '123456789012',
  region: 'ap-northeast-1',
  env: '',
  allowedSignUpEmailDomains: null,
  allowedIpV4AddressRanges: null,
  allowedIpV6AddressRanges: null,
});

const sources = {
  'cdk.json': {
    modelIds: cdkJson.context.modelIds,
    defaultModelId: cdkJson.context.defaultModelId,
  },
  'self-hosting-template.ts': {
    modelIds: selfHostingTemplateParams.modelIds,
    defaultModelId: selfHostingTemplateParams.defaultModelId,
  },
  'stack-input.ts の既定値': {
    modelIds: stackInputDefaults.modelIds,
    defaultModelId: stackInputDefaults.defaultModelId,
  },
};

const pricedModelIds = Object.keys(modelPricing.models);

describe('モデル ID の設定の整合', () => {
  test('3 か所の modelIds が同じ', () => {
    expect(sources['self-hosting-template.ts'].modelIds).toEqual(sources['cdk.json'].modelIds);
    expect(sources['stack-input.ts の既定値'].modelIds).toEqual(sources['cdk.json'].modelIds);
  });

  test('3 か所の defaultModelId が同じ', () => {
    expect(sources['self-hosting-template.ts'].defaultModelId).toBe(
      sources['cdk.json'].defaultModelId,
    );
    expect(sources['stack-input.ts の既定値'].defaultModelId).toBe(
      sources['cdk.json'].defaultModelId,
    );
  });

  describe.each(Object.entries(sources))('%s', (_name, { modelIds, defaultModelId }) => {
    test('jp. の推論プロファイルだけを使う（国内処理）', () => {
      expect(modelIds).toBeDefined();
      expect(modelIds!.length).toBeGreaterThan(0);
      for (const modelId of modelIds!) {
        expect(modelId).toMatch(/^jp\./);
      }
    });

    test('既定のモデルが modelIds の先頭にある', () => {
      expect(modelIds![0]).toBe(defaultModelId);
    });

    test('すべてのモデルに定義と単価がある', () => {
      for (const modelId of modelIds!) {
        expect(BEDROCK_TEXT_MODELS).toContain(modelId);
        expect(pricedModelIds).toContain(modelId);
      }
    });
  });
});
