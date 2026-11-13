// ClimaScore — Hindi/English i18n translations

export type Language = 'en' | 'hi';

const translations = {
  en: {
    // Header
    appName: 'CLIMASCORE',
    tagline: 'Know the climate risk before you buy.',
    subtitle: 'Hyperlocal environmental intelligence for land and property decisions.',
    language: 'हिंदी',
    
    // Navigation
    home: 'Home',
    analyze: 'Analyze',
    compare: 'Compare',
    about: 'About',
    dataSources: 'Data Sources',
    research: 'Research Analytics',
    
    // Hero
    heroCta: 'Check a Location',
    heroDemo: 'See Demo',
    heroDescription: 'Enter any Indian location — PIN code, address, or coordinates — and get a comprehensive climate risk assessment in seconds.',
    
    // How it works
    howItWorks: 'How It Works',
    step1Title: 'Enter Location',
    step1Desc: 'Search by PIN code, address, or select on the map.',
    step2Title: 'Data Collection',
    step2Desc: 'We gather environmental data from multiple verified sources.',
    step3Title: 'Risk Analysis',
    step3Desc: 'Advanced algorithms compute risk across four dimensions.',
    step4Title: 'Get Report',
    step4Desc: 'Receive an explainable climate risk score with recommendations.',
    
    // Risk Factors
    riskFactors: 'Four Risk Dimensions',
    floodRisk: 'Flood Risk',
    floodRiskDesc: 'Rainfall patterns, historical floods, drainage, water proximity, and elevation.',
    waterStress: 'Water Stress',
    waterStressDesc: 'Groundwater levels, decline trends, rainfall adequacy, and water access.',
    heatRisk: 'Heat Risk',
    heatRiskDesc: 'Temperature trends, extreme heat days, urban heat island, and vegetation cover.',
    terrainRisk: 'Terrain Risk',
    terrainRiskDesc: 'Elevation, slope, drainage characteristics, and proximity to water bodies.',
    
    // Why it matters
    whyItMatters: 'Why Climate Risk Matters',
    whyDesc: 'Climate change is reshaping the value and safety of land and property across India. Informed decisions protect families and investments.',
    
    // Analyze
    searchLocation: 'Search Location',
    enterPinCode: 'Enter PIN Code',
    enterAddress: 'Enter Address',
    useMap: 'Select on Map',
    demoLocations: 'Demo Locations',
    search: 'Search',
    analyzing: 'Analyzing...',
    pinCodePlaceholder: '6-digit PIN code',
    addressPlaceholder: 'City, area, or address',
    
    // Dashboard
    overallScore: 'Overall Climate Risk Score',
    riskLevel: 'Risk Level',
    dataConfidence: 'Data Confidence',
    analyzed: 'Analyzed',
    whyThisScore: 'Why This Score?',
    trendAnalysis: 'Climate Trends',
    recommendations: 'Recommendations',
    dataSourcesTitle: 'Data Sources & Methodology',
    disclaimer: 'Disclaimer',
    generateReport: 'Generate Report',
    downloadReport: 'Download Report',
    printReport: 'Print Report',
    
    // Score labels
    outOf100: '/ 100',
    low: 'Low Risk',
    moderate: 'Moderate Risk',
    high: 'High Risk',
    veryHigh: 'Very High Risk',
    
    // Data status
    liveData: 'Live Data',
    cachedData: 'Cached Data',
    demoData: 'Demo Data',
    unavailable: 'Unavailable',
    
    // Engine
    riskEngine: 'Risk Engine',
    weightedMvp: 'Weighted Formula',
    xgboost: 'XGBoost Model',
    randomForest: 'Random Forest Model',
    logisticRegression: 'Logistic Regression Model',
    mlEnsemble: 'ML Ensemble (Consensus)',
    mlModelsSection: 'Trained Machine Learning Models',
    mlModelsDesc: 'Independent evaluation by trained XGBoost, Random Forest, and Logistic Regression models',
    
    // Confidence
    confidenceTitle: 'Data Confidence',
    confidenceNote: 'Confidence describes data and model coverage, not property safety.',
    dataCompleteness: 'Data Completeness',
    freshness: 'Freshness',
    spatialCoverage: 'Spatial Coverage',
    
    // Comparison
    compareLocations: 'Compare Locations',
    locationA: 'Location A',
    locationB: 'Location B',
    lowerRiskIndicator: 'Lower climate-risk indicator',
    compareNote: 'Comparison is based on climate risk indicators only, not a property recommendation.',
    
    // Report
    climascoreReport: 'CLIMASCORE REPORT',
    generatedAt: 'Generated at',
    reportDisclaimer: 'ClimaScore is an environmental risk indicator and decision-support tool. It is not a guarantee of property safety, future climate conditions, legal suitability, or investment performance.',
    
    // Map
    centerOnLocation: 'Center on Location',
    toggleRiskLayer: 'Toggle Risk Layer',
    toggleTerrain: 'Toggle Terrain',
    resetMap: 'Reset Map',
    
    // Demo banner
    demoBanner: 'DEMO MODE — Environmental values are sample data for prototype demonstration.',
    
    // Trend labels
    rainfallTrend: 'Rainfall Trend (mm)',
    temperatureTrend: 'Temperature Trend (°C)',
    groundwaterTrend: 'Groundwater Depth (m)',
    riskScoreTrend: 'Risk Score Trend',
    
    // About
    aboutTitle: 'About ClimaScore',
    aboutDesc: 'ClimaScore provides hyperlocal climate risk intelligence to help individuals, investors, and urban planners make better-informed decisions about land and property.',
    technology: 'Technology',
    socialImpact: 'Social Impact',
    
    // Footer
    footerNote: 'Built for informed land and property decisions.',
    
    // Dev Panel
    devPanel: 'System Status',
    currentMode: 'Current Mode',
    activeProviders: 'Active Providers',
    mlStatus: 'Computation Engine',
    
    // General
    loading: 'Loading...',
    error: 'Something went wrong',
    retry: 'Try Again',
    back: 'Back',
    close: 'Close',
    share: 'Share',
  },
  hi: {
    appName: 'CLIMASCORE',
    tagline: 'ज़मीन खरीदने से पहले, जलवायु जोखिम जानें।',
    subtitle: 'भूमि और संपत्ति निर्णयों के लिए हाइपरलोकल पर्यावरण बुद्धिमत्ता।',
    language: 'English',
    
    home: 'होम',
    analyze: 'विश्लेषण',
    compare: 'तुलना',
    about: 'हमारे बारे में',
    dataSources: 'डेटा स्रोत',
    research: 'अनुसंधान विश्लेषण',
    
    heroCta: 'स्थान जाँचें',
    heroDemo: 'डेमो देखें',
    heroDescription: 'कोई भी भारतीय स्थान दर्ज करें — पिन कोड, पता, या निर्देशांक — और सेकंडों में व्यापक जलवायु जोखिम मूल्यांकन प्राप्त करें।',
    
    howItWorks: 'यह कैसे काम करता है',
    step1Title: 'स्थान दर्ज करें',
    step1Desc: 'पिन कोड, पता, या मानचित्र पर चुनें।',
    step2Title: 'डेटा संग्रह',
    step2Desc: 'हम कई सत्यापित स्रोतों से पर्यावरण डेटा एकत्र करते हैं।',
    step3Title: 'जोखिम विश्लेषण',
    step3Desc: 'उन्नत एल्गोरिदम चार आयामों में जोखिम की गणना करते हैं।',
    step4Title: 'रिपोर्ट प्राप्त करें',
    step4Desc: 'सिफारिशों के साथ एक स्पष्ट जलवायु जोखिम स्कोर प्राप्त करें।',
    
    riskFactors: 'चार जोखिम आयाम',
    floodRisk: 'बाढ़ जोखिम',
    floodRiskDesc: 'वर्षा पैटर्न, ऐतिहासिक बाढ़, जल निकासी, जल निकटता, और ऊँचाई।',
    waterStress: 'जल तनाव',
    waterStressDesc: 'भूजल स्तर, गिरावट प्रवृत्तियाँ, वर्षा पर्याप्तता, और जल पहुँच।',
    heatRisk: 'गर्मी का जोखिम',
    heatRiskDesc: 'तापमान प्रवृत्तियाँ, अत्यधिक गर्मी के दिन, शहरी ताप द्वीप, और वनस्पति आवरण।',
    terrainRisk: 'भूभाग जोखिम',
    terrainRiskDesc: 'ऊँचाई, ढलान, जल निकासी विशेषताएँ, और जल निकायों से निकटता।',
    
    whyItMatters: 'जलवायु जोखिम क्यों महत्वपूर्ण है',
    whyDesc: 'जलवायु परिवर्तन पूरे भारत में भूमि और संपत्ति के मूल्य और सुरक्षा को नया रूप दे रहा है। सूचित निर्णय परिवारों और निवेशों की रक्षा करते हैं।',
    
    searchLocation: 'स्थान खोजें',
    enterPinCode: 'पिन कोड दर्ज करें',
    enterAddress: 'पता दर्ज करें',
    useMap: 'मानचित्र पर चुनें',
    demoLocations: 'डेमो स्थान',
    search: 'खोजें',
    analyzing: 'विश्लेषण हो रहा है...',
    pinCodePlaceholder: '6-अंकों का पिन कोड',
    addressPlaceholder: 'शहर, क्षेत्र, या पता',
    
    overallScore: 'समग्र जलवायु जोखिम स्कोर',
    riskLevel: 'जोखिम स्तर',
    dataConfidence: 'डेटा विश्वसनीयता',
    analyzed: 'विश्लेषित',
    whyThisScore: 'यह स्कोर क्यों?',
    trendAnalysis: 'जलवायु प्रवृत्तियाँ',
    recommendations: 'सिफारिशें',
    dataSourcesTitle: 'डेटा स्रोत और कार्यप्रणाली',
    disclaimer: 'अस्वीकरण',
    generateReport: 'रिपोर्ट बनाएं',
    downloadReport: 'रिपोर्ट डाउनलोड करें',
    printReport: 'रिपोर्ट प्रिंट करें',
    
    outOf100: '/ 100',
    low: 'कम जोखिम',
    moderate: 'मध्यम जोखिम',
    high: 'उच्च जोखिम',
    veryHigh: 'बहुत उच्च जोखिम',
    
    liveData: 'लाइव डेटा',
    cachedData: 'कैश्ड डेटा',
    demoData: 'डेमो डेटा',
    unavailable: 'अनुपलब्ध',
    
    riskEngine: 'जोखिम इंजन',
    weightedMvp: 'भारित सूत्र',
    xgboost: 'XGBoost मॉडल',
    randomForest: 'रैंडम फ़ॉरेस्ट मॉडल',
    logisticRegression: 'लॉजिस्टिक रिग्रेशन मॉडल',
    mlEnsemble: 'एमएल एन्सेम्बल मॉडल',
    mlModelsSection: 'प्रशिक्षित मशीन लर्निंग मॉडल',
    mlModelsDesc: 'सत्यापित XGBoost, Random Forest और Logistic Regression प्रशिक्षित मॉडल',
    
    confidenceTitle: 'डेटा विश्वसनीयता',
    confidenceNote: 'विश्वसनीयता डेटा और मॉडल कवरेज का वर्णन करती है, संपत्ति सुरक्षा का नहीं।',
    dataCompleteness: 'डेटा पूर्णता',
    freshness: 'ताज़गी',
    spatialCoverage: 'स्थानिक कवरेज',
    
    compareLocations: 'स्थानों की तुलना करें',
    locationA: 'स्थान A',
    locationB: 'स्थान B',
    lowerRiskIndicator: 'कम जलवायु-जोखिम संकेतक',
    compareNote: 'तुलना केवल जलवायु जोखिम संकेतकों पर आधारित है, संपत्ति की सिफारिश नहीं।',
    
    climascoreReport: 'CLIMASCORE रिपोर्ट',
    generatedAt: 'पर उत्पन्न',
    reportDisclaimer: 'ClimaScore एक पर्यावरणीय जोखिम संकेतक और निर्णय-सहायता उपकरण है। यह संपत्ति सुरक्षा, भविष्य की जलवायु स्थितियों, कानूनी उपयुक्तता, या निवेश प्रदर्शन की गारंटी नहीं है।',
    
    centerOnLocation: 'स्थान पर केंद्रित करें',
    toggleRiskLayer: 'जोखिम परत टॉगल करें',
    toggleTerrain: 'भूभाग टॉगल करें',
    resetMap: 'मानचित्र रीसेट करें',
    
    demoBanner: 'डेमो मोड — पर्यावरणीय मान प्रोटोटाइप प्रदर्शन के लिए नमूना डेटा हैं।',
    
    rainfallTrend: 'वर्षा प्रवृत्ति (मिमी)',
    temperatureTrend: 'तापमान प्रवृत्ति (°C)',
    groundwaterTrend: 'भूजल गहराई (मी)',
    riskScoreTrend: 'जोखिम स्कोर प्रवृत्ति',
    
    aboutTitle: 'ClimaScore के बारे में',
    aboutDesc: 'ClimaScore भूमि और संपत्ति के बारे में बेहतर सूचित निर्णय लेने में व्यक्तियों, निवेशकों और शहरी नियोजकों की सहायता के लिए हाइपरलोकल जलवायु जोखिम बुद्धिमत्ता प्रदान करता है।',
    technology: 'प्रौद्योगिकी',
    socialImpact: 'सामाजिक प्रभाव',
    
    footerNote: 'सूचित भूमि और संपत्ति निर्णयों के लिए बनाया गया।',
    
    devPanel: 'सिस्टम स्थिति',
    currentMode: 'वर्तमान मोड',
    activeProviders: 'सक्रिय प्रदाता',
    mlStatus: 'गणना इंजन',
    
    loading: 'लोड हो रहा है...',
    error: 'कुछ गलत हो गया',
    retry: 'पुनः प्रयास करें',
    back: 'वापस',
    close: 'बंद करें',
    share: 'शेयर करें',
  }
} as const;

export type TranslationKey = keyof typeof translations.en;

export function t(key: TranslationKey, lang: Language = 'en'): string {
  return translations[lang]?.[key] || translations.en[key] || key;
}

export default translations;
