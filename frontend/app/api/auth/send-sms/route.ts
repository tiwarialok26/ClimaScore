import { NextRequest, NextResponse } from 'next/server';

export async function POST(req: NextRequest) {
  try {
    let body: any = {};
    try {
      body = await req.json();
    } catch {
      const text = await req.text();
      body = JSON.parse(text || '{}');
    }
    const { phoneNumber, otp } = body;

    if (!phoneNumber || !otp) {
      return NextResponse.json({ error: 'Phone number and OTP are required' }, { status: 400 });
    }

    const cleanNumber = phoneNumber.replace(/\D/g, '');
    const indian10Digit = cleanNumber.slice(-10);

    const fast2smsKey = process.env.FAST2SMS_API_KEY;
    const twoFactorKey = process.env.TWO_FACTOR_API_KEY;
    const twilioSid = process.env.TWILIO_ACCOUNT_SID;
    const twilioAuth = process.env.TWILIO_AUTH_TOKEN;
    const twilioFrom = process.env.TWILIO_PHONE_NUMBER;

    let deliveryStatus = 'simulated';
    let provider = 'terminal_and_gateway';

    // 1. Fast2SMS Provider (India)
    if (fast2smsKey && indian10Digit.length === 10) {
      try {
        const response = await fetch(
          `https://www.fast2sms.com/dev/bulkV2?authorization=${fast2smsKey}&route=otp&variables_values=${otp}&numbers=${indian10Digit}`,
          { headers: { 'cache-control': 'no-cache' } }
        );
        const data = await response.json();
        if (data.return) {
          deliveryStatus = 'delivered';
          provider = 'fast2sms';
        }
      } catch (err) {
        console.error('Fast2SMS gateway error:', err);
      }
    }
    // 2. 2Factor.in Provider (India)
    else if (twoFactorKey && indian10Digit.length === 10) {
      try {
        const response = await fetch(
          `https://2factor.in/API/V1/${twoFactorKey}/SMS/${indian10Digit}/${otp}/CLIMASCORE`
        );
        const data = await response.json();
        if (data.Status === 'Success') {
          deliveryStatus = 'delivered';
          provider = '2factor';
        }
      } catch (err) {
        console.error('2Factor gateway error:', err);
      }
    }
    // 3. Twilio Provider (International)
    else if (twilioSid && twilioAuth && twilioFrom) {
      try {
        const twilioUrl = `https://api.twilio.com/2010-04-01/Accounts/${twilioSid}/Messages.json`;
        const body = new URLSearchParams({
          To: phoneNumber,
          From: twilioFrom,
          Body: `ClimaScore: Your verification code is ${otp}. Valid for 30 seconds.`
        });
        const res = await fetch(twilioUrl, {
          method: 'POST',
          headers: {
            'Authorization': 'Basic ' + Buffer.from(`${twilioSid}:${twilioAuth}`).toString('base64'),
            'Content-Type': 'application/x-www-form-urlencoded'
          },
          body: body.toString()
        });
        if (res.ok) {
          deliveryStatus = 'delivered';
          provider = 'twilio';
        }
      } catch (err) {
        console.error('Twilio gateway error:', err);
      }
    }

    // Always output prominent formatted telecom dispatch log in terminal
    console.log(`\n=============================================================`);
    console.log(`📱 [CLIMASCORE SMS DISPATCH] -> ${phoneNumber}`);
    console.log(`📨 Header/Sender: CLMSCR`);
    console.log(`🔑 Verification Code (OTP): [ ${otp} ]`);
    console.log(`⏱️ Status: Dispatched • Valid for: 30 seconds`);
    console.log(`🌐 Provider: ${provider.toUpperCase()}`);
    console.log(`=============================================================\n`);

    return NextResponse.json({
      success: true,
      deliveryStatus,
      provider,
      phoneNumber
    });
  } catch (error) {
    console.error('Send SMS API Error:', error);
    return NextResponse.json({ error: 'Failed to process SMS dispatch' }, { status: 500 });
  }
}
