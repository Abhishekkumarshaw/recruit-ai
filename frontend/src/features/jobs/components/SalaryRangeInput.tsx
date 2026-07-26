"use client";

import { Input } from "@/components/ui/input";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";

interface SalaryRangeInputProps {
  min?: number;
  max?: number;
  currency?: string;
  onMinChange: (val?: number) => void;
  onMaxChange: (val?: number) => void;
  onCurrencyChange?: (currency: string) => void;
}

export function SalaryRangeInput({
  min,
  max,
  currency = "USD",
  onMinChange,
  onMaxChange,
  onCurrencyChange,
}: SalaryRangeInputProps) {
  return (
    <div className="grid grid-cols-3 gap-2">
      <Input
        type="number"
        placeholder="Min ($)"
        value={min ?? ""}
        onChange={(e) => onMinChange(e.target.value ? Number(e.target.value) : undefined)}
      />
      <Input
        type="number"
        placeholder="Max ($)"
        value={max ?? ""}
        onChange={(e) => onMaxChange(e.target.value ? Number(e.target.value) : undefined)}
      />
      <Select value={currency} onValueChange={(v) => v && onCurrencyChange?.(v)}>
        <SelectTrigger>
          <SelectValue placeholder="Currency" />
        </SelectTrigger>
        <SelectContent>
          <SelectItem value="USD">USD ($)</SelectItem>
          <SelectItem value="EUR">EUR (€)</SelectItem>
          <SelectItem value="GBP">GBP (£)</SelectItem>
          <SelectItem value="CAD">CAD ($)</SelectItem>
          <SelectItem value="AUD">AUD ($)</SelectItem>
        </SelectContent>
      </Select>
    </div>
  );
}
