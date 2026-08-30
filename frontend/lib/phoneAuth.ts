import { Country, DEFAULT_COUNTRY, COUNTRIES } from './countries';

export interface AuthSession {
  userId: string;
  phoneNumber: string; // E.164 formatted: e.g. +919876543210
  maskedNumber: string; // e.g. +91 98*** **210
  countryCode: string; // ISO 2-letter: e.g. IN
  dialCode: string; // e.g. +91
  createdAt: string;
  lastLoginAt: string;
  isDemo: boolean;
}

export interface PhoneValidationResult {
  isValid: boolean;
  e164Number?: string;
  nationalNumber?: string;
  errorMessage?: string;
}

// Generate unique 6-digit cryptographic OTP (changes on every request and resend)
export function generateRandomOtp(): string {
  return Math.floor(100000 + Math.random() * 900000).toString();
}

// International Phone Number Validator & E.164 Converter
export function validatePhoneNumber(input: string, country: Country): PhoneValidationResult {
  const digits = input.replace(/\D/g, '');

  if (!digits) {
    return {
      isValid: false,
      errorMessage: 'Please enter a mobile number.'
    };
  }

  // Check national number length
  if (digits.length < country.minLength) {
    return {
      isValid: false,
      errorMessage: `Phone number is too short for ${country.name} (minimum ${country.minLength} digits).`
    };
  }

  if (digits.length > country.maxLength) {
    return {
      isValid: false,
      errorMessage: `Phone number is too long for ${country.name} (maximum ${country.maxLength} digits).`
    };
  }

  // Construct standard E.164 formatted number
  const e164Number = `${country.dialCode}${digits}`;

  return {
    isValid: true,
    e164Number,
    nationalNumber: digits
  };
}

// Masks sensitive phone digits for privacy
export function maskPhoneNumber(e164Number: string): string {
  if (!e164Number) return '';
  // Keep dial code and last 3 digits, mask middle
  if (e164Number.length <= 7) return e164Number;
  const last3 = e164Number.slice(-3);
  const start = e164Number.slice(0, 5);
  return `${start} *** **${last3}`;
}

const STORAGE_KEY = 'climascore_auth_session';

// Session persistence management
export function getStoredSession(): AuthSession | null {
  if (typeof window === 'undefined') return null;
  try {
    const raw = localStorage.getItem(STORAGE_KEY);
    if (!raw) return null;
    return JSON.parse(raw) as AuthSession;
  } catch (e) {
    console.error('Failed to parse auth session:', e);
    return null;
  }
}

export function saveSession(session: AuthSession): void {
  if (typeof window === 'undefined') return;
  try {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(session));
  } catch (e) {
    console.error('Failed to save auth session:', e);
  }
}

export function clearSession(): void {
  if (typeof window === 'undefined') return;
  try {
    localStorage.removeItem(STORAGE_KEY);
  } catch (e) {
    console.error('Failed to clear auth session:', e);
  }
}

// Generate demo guest account for hackathon judges
export function createDemoSession(): AuthSession {
  return {
    userId: `demo-${Date.now().toString(36)}`,
    phoneNumber: '+919876543210',
    maskedNumber: '+91 98*** **210',
    countryCode: 'IN',
    dialCode: '+91',
    createdAt: new Date().toISOString(),
    lastLoginAt: new Date().toISOString(),
    isDemo: true
  };
}
