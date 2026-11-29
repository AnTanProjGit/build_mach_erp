/**
 * Tests for branchOverheads utility.
 */

import { describe, it, expect } from 'vitest';
import { BRANCH_OVERHEAD_CATEGORIES } from '../utils/branchOverheads';

describe('BRANCH_OVERHEAD_CATEGORIES', () => {
  it('should have all expected categories', () => {
    const categoryIds = BRANCH_OVERHEAD_CATEGORIES.map((c) => c.id);

    const expected = [
      'office_itr_salary',
      'aho',
      'leasing',
      'taxes',
      'other',
    ];

    for (const expectedId of expected) {
      expect(categoryIds).toContain(expectedId);
    }
  });

  it('should have exactly 5 categories', () => {
    expect(BRANCH_OVERHEAD_CATEGORIES).toHaveLength(5);
  });

  it('should have label, shortLabel, and styling for each category', () => {
    for (const cat of BRANCH_OVERHEAD_CATEGORIES) {
      expect(cat.id).toBeTruthy();
      expect(cat.label).toBeTruthy();
      expect(cat.shortLabel).toBeTruthy();
      expect(cat.defaultNote).toBeTruthy();
      expect(cat.badgeClass).toBeTruthy();
      expect(cat.barClass).toBeTruthy();
    }
  });

  it('should have unique category IDs', () => {
    const ids = BRANCH_OVERHEAD_CATEGORIES.map((c) => c.id);
    const unique = new Set(ids);
    expect(unique.size).toBe(ids.length);
  });
});
