'use client';

import React, { useState, useMemo, useRef, useEffect } from 'react';
import { Search, X, Check } from 'lucide-react';
import { Country, COUNTRIES, searchCountries } from '@/lib/countries';

interface CountrySelectorModalProps {
  isOpen: boolean;
  selectedCountry: Country;
  onSelect: (country: Country) => void;
  onClose: () => void;
}

export default function CountrySelectorModal({
  isOpen,
  selectedCountry,
  onSelect,
  onClose
}: CountrySelectorModalProps) {
  const [search, setSearch] = useState('');
  const searchInputRef = useRef<HTMLInputElement>(null);

  useEffect(() => {
    if (isOpen) {
      setSearch('');
      setTimeout(() => {
        searchInputRef.current?.focus();
      }, 100);
    }
  }, [isOpen]);

  const filteredCountries = useMemo(() => {
    return searchCountries(search);
  }, [search]);

  if (!isOpen) return null;

  return (
    <div className="fixed inset-0 z-50 bg-slate-950/60 backdrop-blur-sm flex items-center justify-center p-4">
      <div className="bg-white rounded-3xl max-w-md w-full p-6 shadow-2xl border border-slate-200 flex flex-col max-h-[85vh] animate-in fade-in zoom-in-95 duration-150">
        {/* Header */}
        <div className="flex items-center justify-between pb-4 border-b border-slate-100">
          <div>
            <h3 className="text-xl font-black text-slate-950">Select Country</h3>
            <p className="text-xs font-semibold text-slate-500">Choose your international dialing code</p>
          </div>
          <button
            onClick={onClose}
            className="p-2 rounded-xl text-slate-400 hover:text-slate-700 hover:bg-slate-100 transition-colors"
            aria-label="Close"
          >
            <X size={20} />
          </button>
        </div>

        {/* Search input */}
        <div className="pt-4 pb-3">
          <div className="relative">
            <Search className="absolute left-3.5 top-1/2 -translate-y-1/2 text-slate-400" size={18} />
            <input
              ref={searchInputRef}
              type="text"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              placeholder="Search country name or code..."
              className="w-full pl-10 pr-4 py-3 rounded-xl border-2 border-slate-200 focus:border-slate-950 font-semibold text-sm text-slate-900 focus:outline-none transition-colors"
            />
            {search && (
              <button
                onClick={() => setSearch('')}
                className="absolute right-3 top-1/2 -translate-y-1/2 text-slate-400 hover:text-slate-600"
              >
                <X size={16} />
              </button>
            )}
          </div>
        </div>

        {/* Countries list */}
        <div className="flex-1 overflow-y-auto divide-y divide-slate-100 pr-1 -mr-1">
          {filteredCountries.length === 0 ? (
            <div className="text-center py-10 text-slate-400 font-semibold text-sm">
              No countries found matching "{search}"
            </div>
          ) : (
            filteredCountries.map((country) => {
              const isSelected = country.code === selectedCountry.code;
              return (
                <button
                  key={country.code}
                  onClick={() => {
                    onSelect(country);
                    onClose();
                  }}
                  className={`w-full flex items-center justify-between p-3.5 rounded-xl hover:bg-slate-50 transition-colors text-left ${
                    isSelected ? 'bg-slate-50 font-bold' : ''
                  }`}
                >
                  <div className="flex items-center gap-3.5">
                    <span className="text-2xl leading-none">{country.flag}</span>
                    <div>
                      <span className="text-sm font-bold text-slate-900 block leading-tight">{country.name}</span>
                      <span className="text-xs font-semibold text-slate-400">{country.code}</span>
                    </div>
                  </div>
                  <div className="flex items-center gap-2">
                    <span className="text-sm font-black text-slate-700 font-mono bg-slate-100 px-2 py-1 rounded-md">
                      {country.dialCode}
                    </span>
                    {isSelected && <Check size={16} className="text-slate-900" />}
                  </div>
                </button>
              );
            })
          )}
        </div>
      </div>
    </div>
  );
}
