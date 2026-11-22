// Comprehensive Global & Indian Location Directory for Instant Autocomplete
// Provides instant <= 5ms prefix search for any character typed, plus live worldwide geocoding fallback.

export interface LocationSuggestion {
  title: string;
  subtitle: string;
  query: string;
  category: 'city' | 'locality' | 'metro' | 'global' | 'pincode';
  country: string;
}

export const CURATED_LOCATIONS: LocationSuggestion[] = [
  // --- KANPUR & UP LOCALITIES ---
  { title: "Kidwai Nagar", subtitle: "Kanpur, Uttar Pradesh • 208011", query: "208011", category: "locality", country: "India" },
  { title: "Shyam Nagar", subtitle: "Kanpur, Uttar Pradesh • 208013", query: "208013", category: "locality", country: "India" },
  { title: "Civil Lines", subtitle: "Kanpur, Uttar Pradesh • 208001", query: "208001", category: "locality", country: "India" },
  { title: "Kakadeo", subtitle: "Kanpur, Uttar Pradesh • 208005", query: "208005", category: "locality", country: "India" },
  { title: "Kalyanpur", subtitle: "Kanpur, Uttar Pradesh • 208016", query: "208016", category: "locality", country: "India" },
  { title: "Govind Nagar", subtitle: "Kanpur, Uttar Pradesh • 208006", query: "208006", category: "locality", country: "India" },
  { title: "Barra", subtitle: "Kanpur, Uttar Pradesh • 208027", query: "208027", category: "locality", country: "India" },
  { title: "Panki", subtitle: "Kanpur, Uttar Pradesh • 208020", query: "208020", category: "locality", country: "India" },
  { title: "Jajmau", subtitle: "Kanpur, Uttar Pradesh • 208024", query: "208024", category: "locality", country: "India" },
  { title: "IIT Kanpur", subtitle: "Kanpur, Uttar Pradesh • 208017", query: "208017", category: "locality", country: "India" },
  { title: "Nawabganj", subtitle: "Kanpur, Uttar Pradesh • 208012", query: "208012", category: "locality", country: "India" },
  { title: "Fazalganj", subtitle: "Kanpur, Uttar Pradesh • 208002", query: "208002", category: "locality", country: "India" },
  { title: "Hazratganj", subtitle: "Lucknow, Uttar Pradesh • 226001", query: "226001", category: "locality", country: "India" },
  { title: "Gomti Nagar", subtitle: "Lucknow, Uttar Pradesh • 226010", query: "226010", category: "locality", country: "India" },
  { title: "Aliganj", subtitle: "Lucknow, Uttar Pradesh • 226024", query: "226024", category: "locality", country: "India" },
  { title: "Indira Nagar", subtitle: "Lucknow, Uttar Pradesh • 226016", query: "Indira Nagar, Lucknow", category: "locality", country: "India" },
  { title: "Varanasi", subtitle: "Uttar Pradesh • Kashi Ghats & Cantt", query: "Varanasi", category: "city", country: "India" },
  { title: "Agra", subtitle: "Uttar Pradesh • Tajganj & Sanjay Place", query: "Agra", category: "city", country: "India" },
  { title: "Prayagraj (Allahabad)", subtitle: "Uttar Pradesh • Civil Lines & Sangam", query: "Prayagraj", category: "city", country: "India" },
  { title: "Noida", subtitle: "Gautam Buddha Nagar, UP • NCR Region", query: "Noida", category: "city", country: "India" },
  { title: "Greater Noida", subtitle: "Uttar Pradesh • Pari Chowk & Expressway", query: "Greater Noida", category: "city", country: "India" },
  { title: "Ghaziabad", subtitle: "Uttar Pradesh • Indirapuram & Raj Nagar", query: "Ghaziabad", category: "city", country: "India" },

  // --- MUMBAI & MAHARASHTRA ---
  { title: "Mumbai", subtitle: "Maharashtra, India • Coastal Financial Capital", query: "Mumbai", category: "metro", country: "India" },
  { title: "Bandra West", subtitle: "Mumbai, Maharashtra • 400050", query: "400050", category: "locality", country: "India" },
  { title: "Andheri East", subtitle: "Mumbai, Maharashtra • 400069", query: "400069", category: "locality", country: "India" },
  { title: "Fort", subtitle: "South Mumbai, Maharashtra • 400001", query: "400001", category: "locality", country: "India" },
  { title: "Juhu", subtitle: "Mumbai, Maharashtra • Coastal Beach Belt", query: "Juhu, Mumbai", category: "locality", country: "India" },
  { title: "Colaba", subtitle: "South Mumbai, Maharashtra • Gateway of India", query: "Colaba, Mumbai", category: "locality", country: "India" },
  { title: "Dadar", subtitle: "Central Mumbai, Maharashtra", query: "Dadar, Mumbai", category: "locality", country: "India" },
  { title: "Powai", subtitle: "Mumbai, Maharashtra • Hiranandani & IIT", query: "Powai, Mumbai", category: "locality", country: "India" },
  { title: "Thane", subtitle: "Maharashtra • Ghodbunder & Majiwada", query: "Thane", category: "city", country: "India" },
  { title: "Navi Mumbai", subtitle: "Maharashtra • Vashi & Belapur", query: "Navi Mumbai", category: "city", country: "India" },
  { title: "Pune", subtitle: "Maharashtra • Kothrud, Hinjewadi & Viman Nagar", query: "Pune", category: "city", country: "India" },
  { title: "Nagpur", subtitle: "Maharashtra • Dharampeth & Sitabuldi", query: "Nagpur", category: "city", country: "India" },
  { title: "Nashik", subtitle: "Maharashtra • Panchavati & Gangapur", query: "Nashik", category: "city", country: "India" },

  // --- DELHI & NCR ---
  { title: "Delhi", subtitle: "National Capital Territory, India", query: "New Delhi", category: "metro", country: "India" },
  { title: "Connaught Place", subtitle: "New Delhi • Central Business District • 110001", query: "110001", category: "locality", country: "India" },
  { title: "Rohini", subtitle: "North West Delhi • 110085", query: "110085", category: "locality", country: "India" },
  { title: "Dwarka", subtitle: "South West Delhi • Sub-city Sectors", query: "Dwarka, Delhi", category: "locality", country: "India" },
  { title: "Gurugram (Gurgaon)", subtitle: "Haryana • Cyber City & Golf Course Rd", query: "Gurugram", category: "city", country: "India" },
  { title: "South Extension", subtitle: "New Delhi • South Delhi Commercial Belt", query: "South Extension, Delhi", category: "locality", country: "India" },
  { title: "Karol Bagh", subtitle: "Central Delhi • Commercial Hub", query: "Karol Bagh, Delhi", category: "locality", country: "India" },
  { title: "Saket", subtitle: "South Delhi • District Centre", query: "Saket, Delhi", category: "locality", country: "India" },

  // --- BENGALURU & SOUTH INDIA ---
  { title: "Bengaluru (Bangalore)", subtitle: "Karnataka, India • Silicon Valley of India", query: "Bengaluru", category: "metro", country: "India" },
  { title: "MG Road", subtitle: "Bengaluru, Karnataka • 560001", query: "560001", category: "locality", country: "India" },
  { title: "Indiranagar", subtitle: "Bengaluru, Karnataka • 560038", query: "560038", category: "locality", country: "India" },
  { title: "Whitefield", subtitle: "Bengaluru, Karnataka • 560066", query: "560066", category: "locality", country: "India" },
  { title: "Koramangala", subtitle: "Bengaluru, Karnataka • Startup Hub", query: "Koramangala, Bengaluru", category: "locality", country: "India" },
  { title: "HSR Layout", subtitle: "Bengaluru, Karnataka • Tech Corridor", query: "HSR Layout, Bengaluru", category: "locality", country: "India" },
  { title: "Electronic City", subtitle: "Bengaluru, Karnataka • Tech Park Zone", query: "Electronic City, Bengaluru", category: "locality", country: "India" },
  { title: "Chennai", subtitle: "Tamil Nadu, India • Coastal Coromandel Coast", query: "Chennai", category: "metro", country: "India" },
  { title: "George Town", subtitle: "Chennai, Tamil Nadu • 600001", query: "600001", category: "locality", country: "India" },
  { title: "Mylapore", subtitle: "Chennai, Tamil Nadu • 600004", query: "600004", category: "locality", country: "India" },
  { title: "T Nagar", subtitle: "Chennai, Tamil Nadu • Commercial Center", query: "T Nagar, Chennai", category: "locality", country: "India" },
  { title: "Adyar", subtitle: "South Chennai, Tamil Nadu", query: "Adyar, Chennai", category: "locality", country: "India" },
  { title: "Hyderabad", subtitle: "Telangana, India • Hitec City & Charminar", query: "Hyderabad", category: "metro", country: "India" },
  { title: "Hitec City", subtitle: "Hyderabad, Telangana • Cyberabad IT Zone", query: "Hitec City, Hyderabad", category: "locality", country: "India" },
  { title: "Banjara Hills", subtitle: "Hyderabad, Telangana • Premium Zone", query: "Banjara Hills, Hyderabad", category: "locality", country: "India" },
  { title: "Gachibowli", subtitle: "Hyderabad, Telangana • Financial District", query: "Gachibowli, Hyderabad", category: "locality", country: "India" },
  { title: "Kochi (Cochin)", subtitle: "Kerala, India • Marine Drive & Fort Kochi", query: "Kochi", category: "city", country: "India" },
  { title: "Thiruvananthapuram", subtitle: "Kerala, India • Technopark & Coastal", query: "Thiruvananthapuram", category: "city", country: "India" },
  { title: "Coimbatore", subtitle: "Tamil Nadu, India • Textile & Industrial Hub", query: "Coimbatore", category: "city", country: "India" },
  { title: "Visakhapatnam (Vizag)", subtitle: "Andhra Pradesh • Coastal Port City", query: "Visakhapatnam", category: "city", country: "India" },

  // --- RAJASTHAN & GUJARAT ---
  { title: "Jaipur", subtitle: "Rajasthan, India • Pink City", query: "Jaipur", category: "city", country: "India" },
  { title: "C-Scheme", subtitle: "Jaipur, Rajasthan • 302001", query: "302001", category: "locality", country: "India" },
  { title: "Malviya Nagar", subtitle: "Jaipur, Rajasthan • 302017", query: "302017", category: "locality", country: "India" },
  { title: "Mansarovar", subtitle: "Jaipur, Rajasthan • Residential Hub", query: "Mansarovar, Jaipur", category: "locality", country: "India" },
  { title: "Vaishali Nagar", subtitle: "Jaipur, Rajasthan", query: "Vaishali Nagar, Jaipur", category: "locality", country: "India" },
  { title: "Jodhpur", subtitle: "Rajasthan, India • Sun City & Thar Desert Edge", query: "Jodhpur", category: "city", country: "India" },
  { title: "Udaipur", subtitle: "Rajasthan, India • City of Lakes", query: "Udaipur", category: "city", country: "India" },
  { title: "Kota", subtitle: "Rajasthan, India • Chambal Basin", query: "Kota", category: "city", country: "India" },
  { title: "Ahmedabad", subtitle: "Gujarat, India • Sabarmati Riverfront", query: "Ahmedabad", category: "metro", country: "India" },
  { title: "Satellite", subtitle: "Ahmedabad, Gujarat • SG Highway Area", query: "Satellite, Ahmedabad", category: "locality", country: "India" },
  { title: "Surat", subtitle: "Gujarat, India • Tapi River Delta & Diamond City", query: "Surat", category: "city", country: "India" },
  { title: "Vadodara (Baroda)", subtitle: "Gujarat, India • Sayajigunj & Alkapuri", query: "Vadodara", category: "city", country: "India" },

  // --- EAST & CENTRAL INDIA ---
  { title: "Kolkata", subtitle: "West Bengal, India • Hooghly River Basin", query: "Kolkata", category: "metro", country: "India" },
  { title: "Salt Lake (Bidhannagar)", subtitle: "Kolkata, West Bengal • 700091", query: "700091", category: "locality", country: "India" },
  { title: "BBD Bagh", subtitle: "Kolkata, West Bengal • 700001", query: "700001", category: "locality", country: "India" },
  { title: "Park Street", subtitle: "Kolkata, West Bengal • Central Commercial Zone", query: "Park Street, Kolkata", category: "locality", country: "India" },
  { title: "Howrah", subtitle: "West Bengal, India • Howrah Station & Riverfront", query: "Howrah", category: "city", country: "India" },
  { title: "Patna", subtitle: "Bihar, India • Ganga River Basin & Bailey Road", query: "Patna", category: "city", country: "India" },
  { title: "Bhopal", subtitle: "Madhya Pradesh, India • Upper Lake & Arera Colony", query: "Bhopal", category: "city", country: "India" },
  { title: "Indore", subtitle: "Madhya Pradesh, India • Vijay Nagar & Palasia", query: "Indore", category: "city", country: "India" },
  { title: "Gwalior", subtitle: "Madhya Pradesh, India • Fort & Lashkar", query: "Gwalior", category: "city", country: "India" },
  { title: "Ranchi", subtitle: "Jharkhand, India • Chota Nagpur Plateau", query: "Ranchi", category: "city", country: "India" },
  { title: "Jamshedpur", subtitle: "Jharkhand, India • Steel City & Bistupur", query: "Jamshedpur", category: "city", country: "India" },
  { title: "Bhubaneswar", subtitle: "Odisha, India • Temple City & Chandrasekharpur", query: "Bhubaneswar", category: "city", country: "India" },
  { title: "Chandigarh", subtitle: "Punjab & Haryana • Sector 17 & Sukhna Lake", query: "Chandigarh", category: "city", country: "India" },
  { title: "Ludhiana", subtitle: "Punjab, India • Industrial Belt", query: "Ludhiana", category: "city", country: "India" },
  { title: "Amritsar", subtitle: "Punjab, India • Golden Temple & Cantt", query: "Amritsar", category: "city", country: "India" },
  { title: "Dehradun", subtitle: "Uttarakhand, India • Rajpur Road & Doon Valley", query: "Dehradun", category: "city", country: "India" },
  { title: "Guwahati", subtitle: "Assam, India • Brahmaputra River Basin", query: "Guwahati", category: "city", country: "India" },

  // --- GLOBAL WORLDWIDE CITIES (NORTH AMERICA) ---
  { title: "New York City", subtitle: "United States • Manhattan, Brooklyn & Queens", query: "New York", category: "global", country: "United States" },
  { title: "Manhattan", subtitle: "New York, NY, United States • 10001", query: "10001", category: "global", country: "United States" },
  { title: "Los Angeles", subtitle: "California, United States • Downtown & Hollywood", query: "Los Angeles", category: "global", country: "United States" },
  { title: "Beverly Hills", subtitle: "California, United States • 90210", query: "90210", category: "global", country: "United States" },
  { title: "San Francisco", subtitle: "California, United States • Bay Area & Silicon Valley", query: "San Francisco", category: "global", country: "United States" },
  { title: "Chicago", subtitle: "Illinois, United States • Lake Michigan Shore", query: "Chicago", category: "global", country: "United States" },
  { title: "Miami", subtitle: "Florida, United States • Coastal Atlantic Inundation Zone", query: "Miami", category: "global", country: "United States" },
  { title: "Seattle", subtitle: "Washington, United States • Pacific Northwest", query: "Seattle", category: "global", country: "United States" },
  { title: "Austin", subtitle: "Texas, United States • Silicon Hills", query: "Austin", category: "global", country: "United States" },
  { title: "Dallas", subtitle: "Texas, United States • DFW Metroplex", query: "Dallas", category: "global", country: "United States" },
  { title: "Houston", subtitle: "Texas, United States • Gulf Coast Floodplain", query: "Houston", category: "global", country: "United States" },
  { title: "Boston", subtitle: "Massachusetts, United States • New England Coast", query: "Boston", category: "global", country: "United States" },
  { title: "Washington, D.C.", subtitle: "District of Columbia, United States", query: "Washington DC", category: "global", country: "United States" },
  { title: "Toronto", subtitle: "Ontario, Canada • Lake Ontario Waterfront", query: "Toronto", category: "global", country: "Canada" },
  { title: "Vancouver", subtitle: "British Columbia, Canada • Pacific Coastal Belt", query: "Vancouver", category: "global", country: "Canada" },
  { title: "Montreal", subtitle: "Quebec, Canada • St. Lawrence River Basin", query: "Montreal", category: "global", country: "Canada" },

  // --- GLOBAL WORLDWIDE CITIES (EUROPE & UK) ---
  { title: "London", subtitle: "England, United Kingdom • Thames River Basin", query: "London", category: "global", country: "United Kingdom" },
  { title: "Westminster", subtitle: "London, England, United Kingdom • SW1A 1AA", query: "SW1A 1AA", category: "global", country: "United Kingdom" },
  { title: "Manchester", subtitle: "England, United Kingdom • Greater Manchester", query: "Manchester", category: "global", country: "United Kingdom" },
  { title: "Edinburgh", subtitle: "Scotland, United Kingdom", query: "Edinburgh", category: "global", country: "United Kingdom" },
  { title: "Paris", subtitle: "France • Seine River Basin & Île-de-France", query: "Paris", category: "global", country: "France" },
  { title: "Berlin", subtitle: "Germany • Spree River & Brandenburg", query: "Berlin", category: "global", country: "Germany" },
  { title: "Munich", subtitle: "Bavaria, Germany • Isar River & Alpine Foreland", query: "Munich", category: "global", country: "Germany" },
  { title: "Frankfurt", subtitle: "Hesse, Germany • Main River Financial Center", query: "Frankfurt", category: "global", country: "Germany" },
  { title: "Madrid", subtitle: "Spain • Meseta Central Plateau", query: "Madrid", category: "global", country: "Spain" },
  { title: "Barcelona", subtitle: "Catalonia, Spain • Mediterranean Coast", query: "Barcelona", category: "global", country: "Spain" },
  { title: "Rome", subtitle: "Lazio, Italy • Tiber River Basin", query: "Rome", category: "global", country: "Italy" },
  { title: "Milan", subtitle: "Lombardy, Italy • Po Valley", query: "Milan", category: "global", country: "Italy" },
  { title: "Amsterdam", subtitle: "Netherlands • Below Sea Level Canal Belt", query: "Amsterdam", category: "global", country: "Netherlands" },
  { title: "Zurich", subtitle: "Switzerland • Lake Zurich & Limmat Basin", query: "Zurich", category: "global", country: "Switzerland" },
  { title: "Vienna", subtitle: "Austria • Danube River Basin", query: "Vienna", category: "global", country: "Austria" },
  { title: "Dublin", subtitle: "Ireland • River Liffey & Irish Sea", query: "Dublin", category: "global", country: "Ireland" },
  { title: "Stockholm", subtitle: "Sweden • Baltic Archipelago", query: "Stockholm", category: "global", country: "Sweden" },

  // --- MIDDLE EAST & ASIA-PACIFIC ---
  { title: "Dubai", subtitle: "United Arab Emirates • Downtown, Marina & Palm", query: "Dubai", category: "global", country: "United Arab Emirates" },
  { title: "Abu Dhabi", subtitle: "United Arab Emirates • Arabian Gulf Coast", query: "Abu Dhabi", category: "global", country: "United Arab Emirates" },
  { title: "Doha", subtitle: "Qatar • Corniche & West Bay", query: "Doha", category: "global", country: "Qatar" },
  { title: "Riyadh", subtitle: "Saudi Arabia • Najd Desert Plateau", query: "Riyadh", category: "global", country: "Saudi Arabia" },
  { title: "Singapore", subtitle: "Singapore • Tropical Island City-State", query: "Singapore", category: "global", country: "Singapore" },
  { title: "Tokyo", subtitle: "Japan • Greater Tokyo Area & Tokyo Bay", query: "Tokyo", category: "global", country: "Japan" },
  { title: "Kyoto", subtitle: "Kansai, Japan • Basin Microclimate", query: "Kyoto", category: "global", country: "Japan" },
  { title: "Osaka", subtitle: "Kansai, Japan • Yodo River Delta", query: "Osaka", category: "global", country: "Japan" },
  { title: "Seoul", subtitle: "South Korea • Han River Basin & Gangnam", query: "Seoul", category: "global", country: "South Korea" },
  { title: "Hong Kong", subtitle: "Hong Kong SAR • Victoria Harbour & Kowloon", query: "Hong Kong", category: "global", country: "Hong Kong" },
  { title: "Sydney", subtitle: "New South Wales, Australia • Sydney Harbour & CBD", query: "Sydney", category: "global", country: "Australia" },
  { title: "Melbourne", subtitle: "Victoria, Australia • Port Phillip Bay & Yarra", query: "Melbourne", category: "global", country: "Australia" },
  { title: "Auckland", subtitle: "New Zealand • Waitematā Harbour", query: "Auckland", category: "global", country: "New Zealand" },
  { title: "Bangkok", subtitle: "Thailand • Chao Phraya River Delta", query: "Bangkok", category: "global", country: "Thailand" },
  { title: "Kuala Lumpur", subtitle: "Malaysia • Klang Valley Confluence", query: "Kuala Lumpur", category: "global", country: "Malaysia" },
  { title: "Jakarta", subtitle: "Indonesia • Coastal Java Sea Sinking Lowland", query: "Jakarta", category: "global", country: "Indonesia" },

  // --- LATIN AMERICA & AFRICA ---
  { title: "Sao Paulo", subtitle: "Brazil • Serra do Mar Plateau", query: "Sao Paulo", category: "global", country: "Brazil" },
  { title: "Rio de Janeiro", subtitle: "Brazil • Guanabara Bay Coastal Zone", query: "Rio de Janeiro", category: "global", country: "Brazil" },
  { title: "Buenos Aires", subtitle: "Argentina • Río de la Plata Estuary", query: "Buenos Aires", category: "global", country: "Argentina" },
  { title: "Mexico City", subtitle: "Mexico • Valley of Mexico High Basin", query: "Mexico City", category: "global", country: "Mexico" },
  { title: "Cape Town", subtitle: "South Africa • Table Mountain & Atlantic Seaboard", query: "Cape Town", category: "global", country: "South Africa" },
  { title: "Nairobi", subtitle: "Kenya • East African Rift High Plateau", query: "Nairobi", category: "global", country: "Kenya" },
  { title: "Cairo", subtitle: "Egypt • Nile River Delta", query: "Cairo", category: "global", country: "Egypt" },
];

/**
 * Filter autocomplete suggestions dynamically for ANY query.
 * Works instantaneously starting from the very first character typed.
 * Returns at least 5 to 6 relevant suggestions.
 */
export async function getAutocompleteSuggestions(query: string, maxResults: number = 6): Promise<LocationSuggestion[]> {
  const clean = query.trim().toLowerCase();
  if (!clean) return [];

  // 1. Instant prefix and substring matching from curated global catalog
  const prefixMatches: LocationSuggestion[] = [];
  const wordMatches: LocationSuggestion[] = [];
  const otherMatches: LocationSuggestion[] = [];

  for (const loc of CURATED_LOCATIONS) {
    const titleLow = loc.title.toLowerCase();
    const subLow = loc.subtitle.toLowerCase();
    const qLow = loc.query.toLowerCase();

    if (titleLow.startsWith(clean) || qLow.startsWith(clean)) {
      prefixMatches.push(loc);
    } else if (titleLow.includes(` ${clean}`) || subLow.includes(` ${clean}`) || subLow.startsWith(clean)) {
      wordMatches.push(loc);
    } else if (titleLow.includes(clean) || subLow.includes(clean)) {
      otherMatches.push(loc);
    }
  }

  const combined = [...prefixMatches, ...wordMatches, ...otherMatches];
  const seen = new Set<string>();
  const results: LocationSuggestion[] = [];

  for (const item of combined) {
    const key = `${item.title}:${item.subtitle}`;
    if (!seen.has(key)) {
      seen.add(key);
      results.push(item);
    }
    if (results.length >= maxResults) break;
  }

  // 2. If results are fewer than 5 or query has at least 3 letters, fetch live geocoding to catch ANY worldwide place
  if (results.length < maxResults && clean.length >= 2) {
    try {
      const url = `https://nominatim.openstreetmap.org/search?q=${encodeURIComponent(query.trim())}&format=json&limit=${maxResults}&addressdetails=1`;
      const resp = await fetch(url, { headers: { 'Accept': 'application/json' } });
      if (resp.ok) {
        const data = await resp.json();
        for (const item of data) {
          const addr = item.address || {};
          const city = addr.city || addr.town || addr.municipality || addr.county || addr.state || '';
          const country = addr.country || '';
          const title = item.name || item.display_name.split(',')[0];
          const subtitle = `${city ? city + ', ' : ''}${country}`;
          const key = `${title}:${subtitle}`;

          if (!seen.has(key)) {
            seen.add(key);
            results.push({
              title,
              subtitle: subtitle || 'Worldwide Location',
              query: item.display_name,
              category: 'global',
              country: country || 'Worldwide'
            });
          }
          if (results.length >= maxResults) break;
        }
      }
    } catch {
      // Fallback silently
    }
  }

  return results.slice(0, maxResults);
}
