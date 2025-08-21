/**
 * i18n Configuration
 * Sets up react-i18next with language detection and resource loading
 */

import i18n from 'i18next';
import { initReactI18next } from 'react-i18next';
import LanguageDetector from 'i18next-browser-languagedetector';
import Backend from 'i18next-http-backend';

// Import translation resources
import enTranslations from './locales/en.json';
import arTranslations from './locales/ar.json';

const resources = {
  en: {
    translation: enTranslations,
  },
  ar: {
    translation: arTranslations,
  },
};

// Configure language detection options
const detectionOptions = {
  // Order of language detection methods
  order: ['localStorage', 'navigator', 'htmlTag', 'path', 'subdomain'],
  
  // Where to store detected language
  caches: ['localStorage'],
  
  // Look for language in these keys
  lookupLocalStorage: 'qualix-language',
  lookupSessionStorage: 'qualix-language',
  
  // Don't convert country code to language code
  convertDetectedLanguage: (lng: string) => lng.split('-')[0],
  
  // Exclude certain paths from detection
  excludeCacheFor: ['cimode'],
  
  // Check only these HTML tag attributes
  htmlTag: document.documentElement,
  
  // Only detect these languages
  checkWhitelist: true,
};

i18n
  // Load translation using http backend
  .use(Backend)
  // Detect user language
  .use(LanguageDetector)
  // Pass the i18n instance to react-i18next
  .use(initReactI18next)
  // Initialize i18next
  .init({
    resources,
    
    // Language detection configuration
    detection: detectionOptions,
    
    // Fallback language
    fallbackLng: 'en',
    
    // Supported languages
    supportedLngs: ['en', 'ar'],
    
    // Don't load a fallback
    load: 'languageOnly',
    
    // Debug mode (disable in production)
    debug: process.env.NODE_ENV === 'development',
    
    // Interpolation options
    interpolation: {
      escapeValue: false, // React already does escaping
      formatSeparator: ',',
    },
    
    // React options
    react: {
      // Wait for translations to be loaded before rendering
      useSuspense: false,
      // Bind events to trigger re-render on language change
      bindI18n: 'languageChanged',
      // Bind events to trigger re-render on namespace loaded
      bindI18nStore: 'added removed',
      // Transaction namespace
      transEmptyNodeValue: '',
      // Transform the node if translation is empty
      transSupportBasicHtmlNodes: true,
      // Which nodes to transform
      transKeepBasicHtmlNodesFor: ['br', 'strong', 'i', 'p'],
    },
    
    // Default namespace
    defaultNS: 'translation',
    ns: ['translation'],
    
    // Backend options for loading translations
    backend: {
      // Path where resources get loaded from
      loadPath: '/locales/{{lng}}.json',
      // Allow cross domain requests
      crossDomain: false,
    },
    
    // Key separator (use false to disable)
    keySeparator: '.',
    nsSeparator: false,
    
    // Pluralization
    pluralSeparator: '_',
    contextSeparator: '_',
    
    // Missing key handling
    saveMissing: process.env.NODE_ENV === 'development',
    missingKeyHandler: (lng, ns, key) => {
      if (process.env.NODE_ENV === 'development') {
        console.warn(`Missing translation key: ${key} for language: ${lng}`);
      }
    },
    
    // Return objects for missing keys
    returnObjects: false,
    returnEmptyString: false,
    returnNull: false,
    
    // Join arrays
    joinArrays: false,
    
    // Clean code options
    cleanCode: true,
    
    // Update missing keys
    updateMissing: false,
    
    // Postprocessing
    postProcess: false,
  });

// Set initial direction based on language
const setDirection = (language: string) => {
  const direction = language === 'ar' ? 'rtl' : 'ltr';
  document.documentElement.dir = direction;
  document.documentElement.lang = language;
  localStorage.setItem('qualix-direction', direction);
};

// Set direction on language change
i18n.on('languageChanged', (lng) => {
  setDirection(lng);
});

// Set initial direction
setDirection(i18n.language);

export default i18n;
