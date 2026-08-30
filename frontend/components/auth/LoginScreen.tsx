'use client';

import React, { useState, useEffect, useRef } from 'react';
import { Shield, Waves, Flame, Droplets, Mountain, KeyRound, CheckCircle2, RefreshCw, AlertCircle, Copy, Check } from 'lucide-react';
import { AuthSession, generateRandomOtp } from '@/lib/phoneAuth';

interface LoginScreenProps {
  onAuthSuccess: (session: AuthSession) => void;
}

export default function LoginScreen({ onAuthSuccess }: LoginScreenProps) {
  const [currentCode, setCurrentCode] = useState<string>('');
  const [expiresAt, setExpiresAt] = useState<number>(0);
  const [timer, setTimer] = useState<number>(30);
  const [canResend, setCanResend] = useState<boolean>(false);
  const [showCodePopup, setShowCodePopup] = useState<boolean>(true);
  const [hasCopied, setHasCopied] = useState<boolean>(false);

  const [otp, setOtp] = useState<string[]>(['', '', '', '', '', '']);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);
  const [isVerifying, setIsVerifying] = useState<boolean>(false);
  const [isSuccess, setIsSuccess] = useState<boolean>(false);

  const inputRefs = useRef<(HTMLInputElement | null)[]>([]);

  // Generate initial code on mount
  useEffect(() => {
    generateNewCode();
  }, []);

  // 30-second countdown timer
  useEffect(() => {
    if (timer > 0) {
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
    } else {
      setCanResend(true);
    }
  }, [timer]);

  const generateNewCode = () => {
    const code = generateRandomOtp();
    const expiry = Date.now() + 30000;
    setCurrentCode(code);
    setExpiresAt(expiry);
    setTimer(30);
    setCanResend(false);
    setOtp(['', '', '', '', '', '']);
    setErrorMessage(null);
    setShowCodePopup(true);
    setHasCopied(false);

    setTimeout(() => {
      inputRefs.current[0]?.focus();
    }, 100);
  };

  const handleInputChange = (index: number, value: string) => {
    setErrorMessage(null);
    const cleaned = value.replace(/\D/g, '');

    if (!cleaned) {
      const newOtp = [...otp];
      newOtp[index] = '';
      setOtp(newOtp);
      return;
    }

    const char = cleaned.slice(-1);
    const newOtp = [...otp];
    newOtp[index] = char;
    setOtp(newOtp);

    // Auto-advance to next input
    if (index < 5 && char) {
      inputRefs.current[index + 1]?.focus();
    }

    // Auto verify when 6 digits are complete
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
      setErrorMessage('कृपया 6-अंकों का पूरा कोड डालें। / Please enter the full 6-digit code.');
      return;
    }

    if (Date.now() > expiresAt || timer === 0) {
      setErrorMessage('यह कोड एक्सपायर (30 सेकंड) हो गया है। कृपया "Get New Code" दबाएं।');
      return;
    }

    if (code !== currentCode) {
      setErrorMessage('गलत कोड! कृपया पॉपअप में दिखाया गया सही 6-अंकों का कोड डालें।');
      return;
    }

    setIsVerifying(true);
    setTimeout(() => {
      setIsSuccess(true);
      setIsVerifying(false);

      setTimeout(() => {
        const session: AuthSession = {
          userId: `usr-${Date.now().toString(36)}`,
          phoneNumber: 'Verified User',
          maskedNumber: 'Verified User',
          countryCode: 'IN',
          dialCode: '+91',
          createdAt: new Date().toISOString(),
          lastLoginAt: new Date().toISOString(),
          isDemo: false
        };
        onAuthSuccess(session);
      }, 500);
    }, 300);
  };

  const autoFillAndVerify = () => {
    const chars = currentCode.split('');
    setOtp(chars);
    setHasCopied(true);
    setShowCodePopup(false);
    verifyCode(currentCode);
  };

  return (
    <div className="min-h-screen bg-slate-50 flex items-center justify-center p-4 sm:p-6 lg:p-8 font-sans selection:bg-slate-900 selection:text-white relative">
      
      {/* ==================== SECURITY POPUP MODAL ==================== */}
      {showCodePopup && (
        <div className="fixed inset-0 z-50 bg-slate-950/60 backdrop-blur-sm flex items-center justify-center p-4">
          <div className="bg-white rounded-3xl max-w-sm w-full p-6 sm:p-8 shadow-2xl border border-slate-200 text-center animate-in fade-in zoom-in-95 duration-150">
            <div className="w-12 h-12 rounded-2xl bg-slate-950 text-white flex items-center justify-center mx-auto mb-4 shadow-md">
              <KeyRound size={24} />
            </div>

            <h3 className="text-xl font-black text-slate-950 mb-1">
              Your Verification Code
            </h3>
            <p className="text-xs text-slate-500 font-semibold mb-5">
              Enter this code to access ClimaScore Dashboard
            </p>

            {/* Prominent Code Display in Popup */}
            <div className="bg-slate-100/80 border-2 border-slate-300 rounded-2xl p-4 mb-4">
              <span className="text-3xl sm:text-4xl font-black tracking-widest text-slate-950 font-mono select-all">
                {currentCode}
              </span>
            </div>

            <div className="flex items-center justify-center gap-1.5 text-xs text-slate-500 font-semibold mb-6">
              <span>Code expires in:</span>
              <strong className="text-slate-900 font-mono font-bold">{timer}s</strong>
            </div>

            <div className="space-y-2.5">
              <button
                onClick={autoFillAndVerify}
                className="w-full py-3.5 rounded-xl bg-slate-950 hover:bg-slate-800 text-white font-bold text-sm shadow-md flex items-center justify-center gap-2 transition-all hover:scale-[1.01]"
              >
                {hasCopied ? <Check size={16} /> : <Copy size={16} />}
                <span>Auto-Fill & Verify</span>
              </button>

              <button
                onClick={() => setShowCodePopup(false)}
                className="w-full py-2.5 rounded-xl bg-slate-100 hover:bg-slate-200 text-slate-700 font-bold text-xs transition-colors"
              >
                Enter Manually
              </button>
            </div>
          </div>
        </div>
      )}

      {/* ==================== MAIN AUTH CARD ==================== */}
      <div className="max-w-5xl w-full bg-white rounded-3xl sm:rounded-[2.5rem] shadow-2xl border border-slate-200/80 overflow-hidden grid grid-cols-1 lg:grid-cols-12 min-h-[600px]">
        
        {/* Left Side: Humanized Property Due Diligence (Desktop only) */}
        <div className="hidden lg:flex lg:col-span-5 bg-slate-900 text-white p-10 flex-col justify-between relative">
          <div>
            <div className="flex items-center gap-3 mb-8">
              <div className="w-10 h-10 rounded-xl bg-white/10 flex items-center justify-center border border-white/20">
                <Shield size={20} className="text-white" />
              </div>
              <div>
                <span className="font-extrabold text-xl tracking-tight text-white block leading-tight">CLIMASCORE</span>
                <span className="text-[11px] font-semibold text-slate-300 tracking-wide">Property Climate Due Diligence</span>
              </div>
            </div>

            <div className="space-y-3">
              <h1 className="text-3xl xl:text-4xl font-extrabold tracking-tight leading-tight text-white">
                Before you buy the land, know the ground reality.
              </h1>
              <p className="text-sm text-slate-300 font-normal leading-relaxed">
                Check real-world waterlogging, borewell water depth, extreme heat, and soil stability before making a property investment.
              </p>
            </div>
          </div>

          <div className="my-8 space-y-3">
            <div className="p-3 rounded-2xl bg-white/[0.05] border border-white/10 flex items-start gap-3">
              <div className="p-2 rounded-xl bg-blue-500/20 text-blue-300 shrink-0 mt-0.5">
                <Waves size={16} />
              </div>
              <div>
                <div className="text-sm font-bold text-white">Rainfall & Waterlogging Risk</div>
                <div className="text-xs text-slate-300 mt-0.5">Monsoon drainage capacity and accumulation history.</div>
              </div>
            </div>

            <div className="p-3 rounded-2xl bg-white/[0.05] border border-white/10 flex items-start gap-3">
              <div className="p-2 rounded-xl bg-cyan-500/20 text-cyan-300 shrink-0 mt-0.5">
                <Droplets size={16} />
              </div>
              <div>
                <div className="text-sm font-bold text-white">Groundwater & Water Security</div>
                <div className="text-xs text-slate-300 mt-0.5">Water table depth and borewell reliability.</div>
              </div>
            </div>

            <div className="p-3 rounded-2xl bg-white/[0.05] border border-white/10 flex items-start gap-3">
              <div className="p-2 rounded-xl bg-amber-500/20 text-amber-300 shrink-0 mt-0.5">
                <Flame size={16} />
              </div>
              <div>
                <div className="text-sm font-bold text-white">Summer Peak Heat Exposure</div>
                <div className="text-xs text-slate-300 mt-0.5">Annual heatwave duration and cooling loads.</div>
              </div>
            </div>

            <div className="p-3 rounded-2xl bg-white/[0.05] border border-white/10 flex items-start gap-3">
              <div className="p-2 rounded-xl bg-emerald-500/20 text-emerald-300 shrink-0 mt-0.5">
                <Mountain size={16} />
              </div>
              <div>
                <div className="text-sm font-bold text-white">Ground Slope & Soil Stability</div>
                <div className="text-xs text-slate-300 mt-0.5">Elevation contours and residential foundation safety.</div>
              </div>
            </div>
          </div>

          <div className="pt-4 border-t border-white/10 flex items-center justify-between text-xs text-slate-300">
            <span className="font-semibold">Independent Property Audit</span>
            <span className="font-semibold text-emerald-400 flex items-center gap-1.5">
              <span className="w-2 h-2 rounded-full bg-emerald-400"></span>
              Official Environmental Records
            </span>
          </div>
        </div>

        {/* Right Side: Verification Code Entry */}
        <div className="lg:col-span-7 p-6 sm:p-10 lg:p-14 flex flex-col justify-between bg-white">
          <div className="lg:hidden flex items-center justify-between pb-6 mb-4 border-b border-slate-100">
            <div className="flex items-center gap-2.5">
              <div className="w-9 h-9 rounded-xl bg-slate-950 flex items-center justify-center text-white font-black text-lg">
                C
              </div>
              <span className="font-black text-lg tracking-tight text-slate-950">CLIMASCORE</span>
            </div>
            <span className="text-[11px] font-semibold px-2 py-1 bg-slate-100 text-slate-600 rounded-md">
              Verification
            </span>
          </div>

          <div className="my-auto w-full max-w-md mx-auto">
            <div className="mb-8">
              <h2 className="text-3xl sm:text-4xl font-black text-slate-950 tracking-tight mb-2">
                Welcome to ClimaScore
              </h2>
              <p className="text-sm font-semibold text-slate-500">
                Enter your 6-digit verification code to access the platform.
              </p>
            </div>

            {/* Quick action to view popup again if closed */}
            <div className="mb-6 flex items-center justify-between p-3 bg-slate-50 border border-slate-200 rounded-2xl">
              <span className="text-xs font-semibold text-slate-600">
                Active Code: <strong className="font-mono text-slate-950 font-bold">{timer > 0 ? currentCode : 'Expired'}</strong>
              </span>
              <button
                onClick={() => setShowCodePopup(true)}
                className="text-xs font-bold text-slate-950 hover:underline flex items-center gap-1"
              >
                <span>View Popup</span>
              </button>
            </div>

            {/* 6-Digit Code Input Grid */}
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
                      : 'border-slate-200 bg-white text-slate-900 focus:border-slate-950 focus:bg-slate-50/50'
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
              className={`w-full py-4 rounded-2xl font-black text-base shadow-lg transition-all flex items-center justify-center gap-2 mb-5 ${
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
                <span>Verify & Enter Dashboard</span>
              )}
            </button>

            {/* Timer & New Code Action */}
            <div className="flex items-center justify-between text-xs font-semibold text-slate-500 pt-2 border-t border-slate-100">
              <div>
                {canResend ? (
                  <button
                    onClick={generateNewCode}
                    className="font-bold text-slate-950 hover:underline flex items-center gap-1.5"
                  >
                    <RefreshCw size={13} />
                    <span>Get New Code</span>
                  </button>
                ) : (
                  <span>Code expires in <strong className="text-slate-900 font-mono font-bold">{timer}s</strong></span>
                )}
              </div>

              <button
                onClick={generateNewCode}
                className="text-slate-600 hover:text-slate-950 hover:underline font-bold"
              >
                Reset Code
              </button>
            </div>
          </div>

          <div className="pt-6 border-t border-slate-100 flex items-center justify-between text-xs font-semibold text-slate-400">
            <span>Secure Access Session</span>
            <span>ClimaScore</span>
          </div>
        </div>

      </div>
    </div>
  );
}
