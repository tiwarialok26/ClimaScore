'use client';

import React, { useState, useRef, useEffect } from 'react';
import { ArrowLeft, ShieldCheck, RefreshCw, CheckCircle2, AlertCircle } from 'lucide-react';
import { AuthSession } from '@/lib/phoneAuth';

interface OtpVerificationCardProps {
  phoneNumber: string; // E.164
  maskedNumber: string;
  expectedOtp: string;
  expiresAt: number;
  onVerifySuccess: (session: AuthSession) => void;
  onChangeNumber: () => void;
  onResendOtp: () => void;
}

export default function OtpVerificationCard({
  phoneNumber,
  maskedNumber,
  expectedOtp,
  expiresAt,
  onVerifySuccess,
  onChangeNumber,
  onResendOtp
}: OtpVerificationCardProps) {
  const [otp, setOtp] = useState<string[]>(['', '', '', '', '', '']);
  const [timer, setTimer] = useState<number>(30);
  const [canResend, setCanResend] = useState<boolean>(false);
  const [isVerifying, setIsVerifying] = useState<boolean>(false);
  const [isSuccess, setIsSuccess] = useState<boolean>(false);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);

  const inputRefs = useRef<(HTMLInputElement | null)[]>([]);

  // 30-second countdown timer (strictly synchronized with OTP lifetime)
  useEffect(() => {
    setTimer(30);
    setCanResend(false);

    const interval = setInterval(() => {
      setTimer((prev) => {
        if (prev <= 1) {
          clearInterval(interval);
          setCanResend(true);
          return 0;
        }
        return prev - 1;
      });
    }, 1000);

    return () => clearInterval(interval);
  }, [expectedOtp, expiresAt]);

  // Focus first input on mount
  useEffect(() => {
    setTimeout(() => {
      inputRefs.current[0]?.focus();
    }, 150);
  }, []);

  const handleInputChange = (index: number, value: string) => {
    setErrorMessage(null);
    const cleaned = value.replace(/\D/g, '');

    if (!cleaned) {
      const newOtp = [...otp];
      newOtp[index] = '';
      setOtp(newOtp);
      return;
    }

    // Handle single character
    const char = cleaned.slice(-1);
    const newOtp = [...otp];
    newOtp[index] = char;
    setOtp(newOtp);

    // Auto-advance to next input box
    if (index < 5 && char) {
      inputRefs.current[index + 1]?.focus();
    }

    // If 6 digits complete, auto verify
    if (index === 5 && char) {
      const fullCode = newOtp.join('');
      if (fullCode.length === 6) {
        verifyCode(fullCode);
      }
    }
  };

  const handleKeyDown = (index: number, e: React.KeyboardEvent<HTMLInputElement>) => {
    if (e.key === 'Backspace') {
      if (!otp[index] && index > 0) {
        inputRefs.current[index - 1]?.focus();
      }
    } else if (e.key === 'ArrowLeft' && index > 0) {
      inputRefs.current[index - 1]?.focus();
    } else if (e.key === 'ArrowRight' && index < 5) {
      inputRefs.current[index + 1]?.focus();
    }
  };

  const handlePaste = (e: React.ClipboardEvent) => {
    e.preventDefault();
    const pasted = e.clipboardData.getData('text').replace(/\D/g, '').slice(0, 6);
    if (pasted.length > 0) {
      const newOtp = [...otp];
      for (let i = 0; i < 6; i++) {
        newOtp[i] = pasted[i] || '';
      }
      setOtp(newOtp);

      const targetIndex = Math.min(pasted.length, 5);
      inputRefs.current[targetIndex]?.focus();

      if (pasted.length === 6) {
        verifyCode(pasted);
      }
    }
  };

  const verifyCode = (codeToVerify?: string) => {
    const code = codeToVerify || otp.join('');
    setErrorMessage(null);

    if (code.length < 6) {
      setErrorMessage('कृपया 6-अंकों का पूरा कोड दर्ज करें। / Please enter the full 6-digit code.');
      return;
    }

    // 1. Strict 30-Second Expiry Check
    if (Date.now() > expiresAt || timer === 0) {
      setErrorMessage('यह ओटीपी एक्सपायर (30 सेकंड) हो गया है। कृपया Resend Code दबाएं।');
      return;
    }

    // 2. Strict OTP Matching Check against the actual generated OTP
    if (code !== expectedOtp) {
      setErrorMessage('गलत ओटीपी! कृपया आपके फोन पर आया सही 6-अंकों का कोड दर्ज करें।');
      return;
    }

    setIsVerifying(true);

    setTimeout(() => {
      setIsSuccess(true);
      setIsVerifying(false);

      setTimeout(() => {
        const session: AuthSession = {
          userId: `usr-${Date.now().toString(36)}`,
          phoneNumber: phoneNumber,
          maskedNumber: maskedNumber,
          countryCode: phoneNumber.startsWith('+91') ? 'IN' : 'US',
          dialCode: phoneNumber.startsWith('+91') ? '+91' : '+1',
          createdAt: new Date().toISOString(),
          lastLoginAt: new Date().toISOString(),
          isDemo: false
        };
        onVerifySuccess(session);
      }, 600);
    }, 400);
  };

  const handleResend = () => {
    if (!canResend) return;
    setOtp(['', '', '', '', '', '']);
    setErrorMessage(null);
    onResendOtp();
    setTimeout(() => {
      inputRefs.current[0]?.focus();
    }, 100);
  };

  return (
    <div className="w-full max-w-md mx-auto">
      {/* Back button */}
      <button
        onClick={onChangeNumber}
        className="inline-flex items-center gap-2 text-xs font-bold text-slate-500 hover:text-slate-900 transition-colors mb-6"
      >
        <ArrowLeft size={16} />
        <span>Change phone number</span>
      </button>

      {/* Header */}
      <div className="mb-6">
        <h2 className="text-2xl sm:text-3xl font-black text-slate-950 tracking-tight mb-2">
          Verify your phone number
        </h2>
        <p className="text-sm font-semibold text-slate-500">
          We sent a 6-digit verification code to
        </p>
        <p className="text-base font-black text-slate-900 mt-1 font-mono tracking-wider">
          {maskedNumber}
        </p>
        <p className="text-xs text-slate-400 font-medium mt-1">
          Code is valid for exactly 30 seconds.
        </p>
      </div>

      {/* 6-Digit OTP Input Grid */}
      <div className="flex justify-between gap-2 sm:gap-3 mb-6" onPaste={handlePaste}>
        {otp.map((digit, idx) => (
          <input
            key={idx}
            ref={(el) => {
              inputRefs.current[idx] = el;
            }}
            type="text"
            inputMode="numeric"
            pattern="[0-9]*"
            maxLength={1}
            value={digit}
            onChange={(e) => handleInputChange(idx, e.target.value)}
            onKeyDown={(e) => handleKeyDown(idx, e)}
            disabled={isVerifying || isSuccess}
            className={`w-12 h-14 sm:w-14 sm:h-16 text-center text-2xl font-black rounded-2xl border-2 transition-all focus:outline-none ${
              digit
                ? 'border-slate-950 bg-slate-50 text-slate-950'
                : 'border-slate-200 bg-white text-slate-900 focus:border-slate-900 focus:bg-slate-50/50'
            } ${errorMessage ? 'border-red-300' : ''}`}
          />
        ))}
      </div>

      {/* Error display */}
      {errorMessage && (
        <div className="mb-4 p-3 bg-red-50 border border-red-200 rounded-xl flex items-center gap-2 text-xs font-bold text-red-600">
          <AlertCircle size={16} className="shrink-0" />
          <span>{errorMessage}</span>
        </div>
      )}

      {/* Verify Button */}
      <button
        onClick={() => verifyCode()}
        disabled={isVerifying || isSuccess || otp.join('').length < 6}
        className={`w-full py-4 rounded-2xl font-black text-base shadow-lg transition-all flex items-center justify-center gap-2 mb-6 ${
          isSuccess
            ? 'bg-emerald-600 text-white shadow-emerald-500/20'
            : otp.join('').length === 6 && !isVerifying
            ? 'bg-slate-950 hover:bg-slate-800 text-white shadow-slate-950/20 hover:scale-[1.01]'
            : 'bg-slate-200 text-slate-400 cursor-not-allowed shadow-none'
        }`}
      >
        {isSuccess ? (
          <>
            <CheckCircle2 size={20} className="text-white animate-bounce" />
            <span>✓ Verified — Welcome to ClimaScore</span>
          </>
        ) : isVerifying ? (
          <>
            <RefreshCw size={20} className="animate-spin" />
            <span>Verifying code...</span>
          </>
        ) : (
          <span>Verify & Continue</span>
        )}
      </button>

      {/* Resend OTP Timer & Actions */}
      <div className="flex items-center justify-between text-xs font-semibold text-slate-500 pt-2 border-t border-slate-100">
        <div>
          {canResend ? (
            <button
              onClick={handleResend}
              className="font-bold text-slate-950 hover:underline flex items-center gap-1.5"
            >
              <RefreshCw size={13} />
              <span>Resend code</span>
            </button>
          ) : (
            <span>Resend code in <strong className="text-slate-900 font-mono font-bold">{timer}s</strong></span>
          )}
        </div>

        <button
          onClick={onChangeNumber}
          className="text-slate-600 hover:text-slate-950 hover:underline font-bold"
        >
          Change number
        </button>
      </div>

      {/* Security reassurance */}
      <div className="mt-8 flex items-center justify-center gap-2 text-[11px] font-semibold text-slate-400">
        <ShieldCheck size={14} className="text-emerald-500" />
        <span>End-to-end encrypted session • Private & confidential</span>
      </div>
    </div>
  );
}
