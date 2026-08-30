export interface Country {
  name: string;
  code: string; // ISO 2-letter
  dialCode: string;
  flag: string;
  format?: string;
  minLength: number;
  maxLength: number;
}

export const COUNTRIES: Country[] = [
  { name: 'India', code: 'IN', dialCode: '+91', flag: '🇮🇳', minLength: 10, maxLength: 10, format: 'XXXXX XXXXX' },
  { name: 'United States', code: 'US', dialCode: '+1', flag: '🇺🇸', minLength: 10, maxLength: 10, format: '(XXX) XXX-XXXX' },
  { name: 'United Kingdom', code: 'GB', dialCode: '+44', flag: '🇬🇧', minLength: 10, maxLength: 10, format: 'XXXX XXXXXX' },
  { name: 'United Arab Emirates', code: 'AE', dialCode: '+971', flag: '🇦🇪', minLength: 9, maxLength: 9, format: 'XX XXX XXXX' },
  { name: 'Canada', code: 'CA', dialCode: '+1', flag: '🇨🇦', minLength: 10, maxLength: 10, format: '(XXX) XXX-XXXX' },
  { name: 'Singapore', code: 'SG', dialCode: '+65', flag: '🇸🇬', minLength: 8, maxLength: 8, format: 'XXXX XXXX' },
  { name: 'Australia', code: 'AU', dialCode: '+61', flag: '🇦🇺', minLength: 9, maxLength: 9, format: 'XXX XXX XXX' },
  { name: 'Germany', code: 'DE', dialCode: '+49', flag: '🇩🇪', minLength: 10, maxLength: 11, format: 'XXX XXXXXXX' },
  { name: 'France', code: 'FR', dialCode: '+33', flag: '🇫🇷', minLength: 9, maxLength: 9, format: 'X XX XX XX XX' },
  { name: 'Japan', code: 'JP', dialCode: '+81', flag: '🇯🇵', minLength: 10, maxLength: 10, format: 'XX XXXX XXXX' },
  { name: 'Saudi Arabia', code: 'SA', dialCode: '+966', flag: '🇸🇦', minLength: 9, maxLength: 9, format: 'XX XXX XXXX' },
  { name: 'Qatar', code: 'QA', dialCode: '+974', flag: '🇶🇦', minLength: 8, maxLength: 8, format: 'XXXX XXXX' },
  { name: 'Kuwait', code: 'KW', dialCode: '+965', flag: '🇰🇼', minLength: 8, maxLength: 8, format: 'XXXX XXXX' },
  { name: 'Oman', code: 'OM', dialCode: '+968', flag: '🇴🇲', minLength: 8, maxLength: 8, format: 'XXXX XXXX' },
  { name: 'Bahrain', code: 'BH', dialCode: '+973', flag: '🇧🇭', minLength: 8, maxLength: 8, format: 'XXXX XXXX' },
  { name: 'Malaysia', code: 'MY', dialCode: '+60', flag: '🇲🇾', minLength: 9, maxLength: 10, format: 'XX XXX XXXX' },
  { name: 'Indonesia', code: 'ID', dialCode: '+62', flag: '🇮🇩', minLength: 9, maxLength: 12, format: 'XXX XXXX XXXX' },
  { name: 'Thailand', code: 'TH', dialCode: '+66', flag: '🇹🇭', minLength: 9, maxLength: 9, format: 'XX XXX XXXX' },
  { name: 'Vietnam', code: 'VN', dialCode: '+84', flag: '🇻🇳', minLength: 9, maxLength: 10, format: 'XX XXX XXXX' },
  { name: 'Philippines', code: 'PH', dialCode: '+63', flag: '🇵🇭', minLength: 10, maxLength: 10, format: 'XXX XXX XXXX' },
  { name: 'New Zealand', code: 'NZ', dialCode: '+64', flag: '🇳🇿', minLength: 8, maxLength: 10, format: 'XX XXX XXXX' },
  { name: 'South Africa', code: 'ZA', dialCode: '+27', flag: '🇿🇦', minLength: 9, maxLength: 9, format: 'XX XXX XXXX' },
  { name: 'Nigeria', code: 'NG', dialCode: '+234', flag: '🇳🇬', minLength: 10, maxLength: 10, format: 'XXX XXX XXXX' },
  { name: 'Kenya', code: 'KE', dialCode: '+254', flag: '🇰🇪', minLength: 9, maxLength: 9, format: 'XXX XXXXXX' },
  { name: 'Egypt', code: 'EG', dialCode: '+20', flag: '🇪🇬', minLength: 10, maxLength: 10, format: 'XX XXXX XXXX' },
  { name: 'Brazil', code: 'BR', dialCode: '+55', flag: '🇧🇷', minLength: 10, maxLength: 11, format: 'XX XXXXX XXXX' },
  { name: 'Mexico', code: 'MX', dialCode: '+52', flag: '🇲🇽', minLength: 10, maxLength: 10, format: 'XXX XXX XXXX' },
  { name: 'Argentina', code: 'AR', dialCode: '+54', flag: '🇦🇷', minLength: 10, maxLength: 11, format: 'XX XXXX XXXX' },
  { name: 'Spain', code: 'ES', dialCode: '+34', flag: '🇪🇸', minLength: 9, maxLength: 9, format: 'XXX XX XX XX' },
  { name: 'Italy', code: 'IT', dialCode: '+39', flag: '🇮🇹', minLength: 9, maxLength: 10, format: 'XXX XXX XXXX' },
  { name: 'Netherlands', code: 'NL', dialCode: '+31', flag: '🇳🇱', minLength: 9, maxLength: 9, format: 'XX XXXXXXXX' },
  { name: 'Switzerland', code: 'CH', dialCode: '+41', flag: '🇨🇭', minLength: 9, maxLength: 9, format: 'XX XXX XX XX' },
  { name: 'Sweden', code: 'SE', dialCode: '+46', flag: '🇸🇪', minLength: 9, maxLength: 9, format: 'XX XXX XX XX' },
  { name: 'Norway', code: 'NO', dialCode: '+47', flag: '🇳🇴', minLength: 8, maxLength: 8, format: 'XXX XX XXX' },
  { name: 'Denmark', code: 'DK', dialCode: '+45', flag: '🇩🇰', minLength: 8, maxLength: 8, format: 'XX XX XX XX' },
  { name: 'Finland', code: 'FI', dialCode: '+358', flag: '🇫🇮', minLength: 9, maxLength: 10, format: 'XX XXX XX XX' },
  { name: 'Ireland', code: 'IE', dialCode: '+353', flag: '🇮🇪', minLength: 9, maxLength: 9, format: 'XX XXX XXXX' },
  { name: 'Poland', code: 'PL', dialCode: '+48', flag: '🇵🇱', minLength: 9, maxLength: 9, format: 'XXX XXX XXX' },
  { name: 'Portugal', code: 'PT', dialCode: '+351', flag: '🇵🇹', minLength: 9, maxLength: 9, format: 'XXX XXX XXX' },
  { name: 'Greece', code: 'GR', dialCode: '+30', flag: '🇬🇷', minLength: 10, maxLength: 10, format: 'XXX XXX XXXX' },
  { name: 'Turkey', code: 'TR', dialCode: '+90', flag: '🇹🇷', minLength: 10, maxLength: 10, format: 'XXX XXX XX XX' },
  { name: 'Israel', code: 'IL', dialCode: '+972', flag: '🇮🇱', minLength: 9, maxLength: 9, format: 'XX XXX XXXX' },
  { name: 'South Korea', code: 'KR', dialCode: '+82', flag: '🇰🇷', minLength: 9, maxLength: 10, format: 'XX XXXX XXXX' },
  { name: 'Hong Kong', code: 'HK', dialCode: '+852', flag: '🇭🇰', minLength: 8, maxLength: 8, format: 'XXXX XXXX' },
  { name: 'Taiwan', code: 'TW', dialCode: '+886', flag: '🇹🇼', minLength: 9, maxLength: 9, format: 'XXX XXX XXX' },
  { name: 'Russia', code: 'RU', dialCode: '+7', flag: '🇷🇺', minLength: 10, maxLength: 10, format: 'XXX XXX-XX-XX' },
  { name: 'Bangladesh', code: 'BD', dialCode: '+880', flag: '🇧🇩', minLength: 10, maxLength: 10, format: 'XXXX XXXXXX' },
  { name: 'Pakistan', code: 'PK', dialCode: '+92', flag: '🇵🇰', minLength: 10, maxLength: 10, format: 'XXX XXXXXXX' },
  { name: 'Sri Lanka', code: 'LK', dialCode: '+94', flag: '🇱🇰', minLength: 9, maxLength: 9, format: 'XX XXX XXXX' },
  { name: 'Nepal', code: 'NP', dialCode: '+977', flag: '🇳🇵', minLength: 10, maxLength: 10, format: 'XX XXXXXXXX' }
];

export const DEFAULT_COUNTRY = COUNTRIES[0]; // India (+91)

export function searchCountries(query: string): Country[] {
  const q = query.toLowerCase().trim();
  if (!q) return COUNTRIES;
  return COUNTRIES.filter(c => 
    c.name.toLowerCase().includes(q) ||
    c.code.toLowerCase().includes(q) ||
    c.dialCode.includes(q)
  );
}
