suggestions_dict = {
    [1, 1]: """Perform normal, standard cybersecurity operations and checks.
               Remain vigilant and report any suspicious activity. 
               Perform regular security checks to ensure baseline protection. 
               Use log analysis to monitor and detect unusual activity.""",
               
    [1, 2]: """Increase monitoring of systems for suspicious activity (e.g., unexpected access, data transfers). 
               Analyze logs for signs of reconnaissance and prepare for potential incident escalation.
               
               Cyber Security Officer: Conduct additional security audits, ensure crew is trained on threats of phishing and credential stuffing. 
               Review critical systems (e.g., bridge and engine room controls) for integrity to block lateral movement attempts with the Chief Engineer and ETO.""",
    
    [1, 3]: """Heighten security measures, restrict access to sensitive systems, and prepare incident response teams. 
               Notify senior officers and shore-based teams of elevated risk. 
               Conduct a thorough review of navigation and critical systems. 
               Consider changing, delaying or halting non-critical operations.
               
               Navigation Officer: Check navigation systems (e.g., ECDIS, GPS) for tampering or anomalies, using backup methods if needed.""", 
               
    [1, 4]: """Activate the incident response plan immediately. 
               Isolate critical systems from networks to stop further compromise. 
               Ensure rapid escalation to mitigate impact.
               
               Port Security Officer: Coordinate with external authorities (e.g. Coast Guard) for support and assistance in managing the incident.""",
    
    [1, 5]: """Attack is likely imminent or ongoing, requiring a full-scale response.
               Take emergency actions to secure all systems, including disconnecting from external networks and shutting down non-essential operations. 
               If possible, restore infected systems and avoid automated systems.

               Captain: Lead responses that prioritize crew safety. Declare emergency to port authorities in compliance with ISPS Code requirements.
               Port Security Officer: Lead the on-site response with port authorities and cybersecurity experts. Document incident for regulatory report.""",
   
    [2, 1]: """Regularly update all software/firmware on ship systems. 
               Enable multi-factor authentication where possible to enhance security.
               Ensure the Cybersecurity Plan is updated and complies with regulatory requirements.
               Conduct periodic cybersecurity training for crew members.""",
               
    [2, 2]: """Assess potential weak points in the ship's systems, especially IT and OT integration.
               Use intrusion detection systems to detect and respond to potential threats more effectively.
               Review access controls, ensuring only authorized personnel can access sensitive systems, reducing the risk of unauthorized entry.
               
               Chief Engineer: Ensure OT systems are secure and IT and OT connections are properly managed.
               Navigation Officer: Verify the integrity of navigation systems (e.g., AIS, ECDIS) and ensure they are not connected to unsecured networks.""",
    
    [2, 3]: """Monitor critical systems in real-time for signs of intrusion or abnormal activity.
               Perform a thorough security audit to identify and mitigate risks.
               Restrict internet access on board to necessary systems/applications, minimizing exposure to external threats.
               
               Captain: Lead implementation of cybersecurity plans. Ensure all crew members understand their roles in maintaining security.""",
               
    [2, 4]: """Activate all available security measures to protect against active threats.
               Disconnect non-essential systems from networks to minimize the attack surface.
               Prepare to execute the incident response plan, including notifying authorities (e.g., flag state, classification societies).
               Consider delaying port calls or other operations.
               
               Chief Engineer: Take immediate steps to isolate OT systems from IT networks to prevent lateral movement of any potential malware, protecting critical operations.""",
    
    [2, 5]: """Shut down all non-critical systems to focus resources on essential operations.
               Engage with incident response teams, both on board and ashore, to manage the crisis effectively.
               Notify flag state authorities and classification societies to ensure compliance and support.
               
               Captain: Make all decisions regarding vessel and crew safety, including changing course or speed to minimize risks and seek safe harbor.
               Port Security Officer: Lead technical responses, utilize external experts and authorities to mitigate impact.""",
               
    [3, 1]: """Ensure Remote Desktop systems are updated with the latest security patches.
               Use strong passwords and multi-factor authentication (MFA) for accounts accessing OT systems
               Implement network segmentation to isolate OT systems and IT networks.
               Conduct regular cybersecurity training on Remote Desktop misuse and credential theft prevention.""",
               
    [3, 2]: """Review Remote Desktop configurations and disable RDP on non-essential systems to limit exposure.
               Implement least privilege access for users with OT system access. 
               Use tools like Windows Defender Credential Guard to protect against PtH attacks.
               Audit logs regularly for suspicious Remote Desktop activity or credential usage.
               
               Chief Engineer: Ensure remote access is secured with additional controls and OT systems are not directly accessible via RDP.""",
    
    [3, 3]: """Disable RDP on non-essential systems and use secure alternatives like VPN with MFA to reduce vulnerabilities.
               Monitor intrusion or abnormal activity related to Remote Desktop and PtH in real time.
               Restrict internet access to only necessary systems to minimize external threats.
               
               Captain (Master): Ensure all crew are aware of heightened risks and ready to execute the incident response plan.""",
               
    [3, 4]: """Disconnect non-essential systems from the network to reduce the attack surface.
               Activate intrusion detection and advanced threat protection systems to counter active threats.
               Prepare to execute the incident response plan, notifying flag state authorities and classification societies.
               Consider delaying port calls or operations if they increase risk exposure.
               
               Electro-Technical Officer: Monitor system logs for Remote Desktop intrusions and contain detected threats to maintain system integrity.""",
    
    [3, 5]: """Shut down non-critical systems to focus resources on essential operations.
               Engage with on board and ashore incident response teams to manage the crisis.
               Notify flag state authorities and classification societies to ensure compliance and support.
               
               Captain (Master): Make decisions on vessel safety, including potential course or speed changes to avoid further exposure.
               Port Security Officer / Fleet SOC Analyst: Lead the technical response, coordinating with external experts to mitigate impacts.""",
               
    [4, 1]: """Perform normal, standard cybersecurity operations and checks.
               Remain vigilant and report any suspicious activity.
               Conduct regular security audits to ensure baseline protection of actuator systems.
               Use log analysis to monitor unusual activity or unauthorized access attempts.""",
               
    [4, 2]: """Increase monitoring for suspicious activity (unexpected access or data transfers to actuator controls.
               Analyze logs for reconnaissance or probing attacks on command interfaces.
               
               Cyber Security Officer: Conduct additional security audits, review critical systems (bridge and engine room controls) for integrity to block lateral movement attempts.
               Electro-Technical Officer: Conduct reviews of all software and firmware on actuator control systems to ensure they are up-to-date and free from known vulnerabilities.""",
    
    [4, 3]: """Restricting access to sensitive systems, especially actuator control interfaces. Notify senior officers and shore-based teams of the elevated risk.
               Conduct a thorough review of critical systems, ensuring actuator controls are secure.
               Consider changing, delaying, or halting non-critical operations to minimize exposure.
               
               Navigation Officer: Check navigation systems (e.g., ECDIS, GPS) for tampering or anomalies, using backup methods if necessary.
               Chief Engineer: Ensure engineering control systems, including actuator interfaces, have robust access controls and monitoring in place.""",
               
    [4, 4]: """Activate the incident response plan immediately, focusing on isolating actuator control systems.
               Isolate critical systems from networks to stop further compromise, including disconnecting actuator interfaces if necessary.
               Ensure rapid escalation to mitigate impact, prioritizing actuator security.
               Coordinate with external authorities (e.g., Coast Guard) for support and assistance.
               
               Electro-Technical Officer: Assist in isolating critical IT and OT systems. Ensure communication channels for actuator controls are secure and free from unauthorized access.""",
    
    [4, 5]: """Attack is likely imminent or ongoing; initiate a full-scale response.
               Take emergency actions to secure all systems, including disconnecting actuator controls from external networks.
               If possible, restore infected systems and avoid compromised automated systems.
               Declare emergency to port authorities in compliance with ISPS Code requirements.
               
               Captain: Lead the response, prioritizing crew safety. Ensure all actuator systems are physically isolated if possible.
               Port Security Officer: Lead on-site response and document the incident for regulatory reporting, focus on actuator-related impacts.""",
                        
    [5, 1]: """Perform routine maintenance and inspections on actuator systems. 
               Monitor vibration sensors and actuator performance logs for early signs of irregularities.
               Ensure compliance with standard cybersecurity protocols to prevent unauthorized access to actuator controls.
               Train crew to recognize and report unexpected oscillations.""",
               
    [5, 2]: """Increase monitoring of actuator systems for abnormal patterns (irregular oscillations or control inputs).
               Analyze control system logs for signs of unauthorized commands or tampering attempts.
               Conduct additional mechanical inspections to ensure actuators are operating within safe parameters.
               Train crew members on recognizing phishing attempts and other social engineering tactics that could lead to system compromise.
               
               Chief Engineer: Inspect propulsion and steering actuators for mechanical stress or unusual vibrations, ensuring alignment with design specifications.""",
    
    [5, 3]: """Restrict access to actuator control systems to essential personnel only.
               Increase surveillance and logging of all activities related to actuator controls to detect any unauthorized changes.
               Prepare contingency plans for manual override of actuator controls.
               Consider reducing operational loads on critical systems (e.g., propulsion) to minimize risk of mechanical failure.
               
               Chief Engineer: Conduct a thorough inspection of actuator mechanical components, focusing on bearings and linkages, to detect signs of induced stress or wear.
               Navigation Officer: Monitor navigation systems linked to actuators (e.g., rudder controls) for anomalies. Cross-check with manual navigation methods if needed.""",
               
    [5, 4]: """Activate the incident response plan immediately.
               Switch to backup or manual controls if possible to stabilize mechanical systems.
               Conduct real-time monitoring of mechanical performance to prevent catastrophic failure.
               Escalate incident to shore-based cybersecurity teams and external authorities.
               
               Electro-Technical Officer: Isolate actuator control interfaces from all external networks and verify the integrity of control software to block malicious inputs.""",
    
    [5, 5]: """Initiate a full-scale emergency response. Disconnect all actuator systems from external networks to halt malicious inputs.
               Shut down non-essential operations to reduce mechanical stress and prevent catastrophic failure.
               Avoid automated systems and restore affected systems using verified backups and manual controls.
               
               Captain: Lead the emergency response, prioritizing crew safety and vessel stability, and declare an emergency to port authorities as per ISPS Code.
               Chief Engineer: Oversee manual stabilization of critical systems (e.g., propulsion, steering) and coordinate with shore-based experts to restore secure control.""",
               
    [6, 1]: """Perform standard cybersecurity checks on unauthorized software presence.
               Monitor CPU, memory, and network usage for unexpected spikes that could indicate crypto mining.
               Maintain up-to-date antivirus and anti-malware software to prevent unauthorized installations.
               Train crew to report signs of system slowdown or unusual network activity promptly.""",
               
    [6, 2]: """Increase monitoring of abnormal CPU or GPU usage patterns indicative of crypto mining.
               Analyze network traffic logs for connections to known crypto mining pools or suspicious external servers.
               Conduct security audits to identify and remove unauthorized software or scripts on critical systems.
               Train crew on recognizing phishing attempts that could install crypto mining malware.
               
               Cyber Security Officer: Review access logs and user permissions to ensure no compromised accounts are enabling crypto mining activities.""",
    
    [6, 3]: """Restrict network access to critical systems to prevent external crypto mining connections.
               Notify senior officers and shore-based cybersecurity teams of elevated risk.
               Monitoring of system performance in real-time to isolate resource-intensive processes.
               Prepare to reduce non-critical operations to maintain performance of essential systems like propulsion and navigation.
               
               Chief Engineer: Monitor engineering systems for performance impacts, ensuring actuators and propulsion systems remain unaffected by resource hijacking.""",
               
    [6, 4]: """Activate the incident response plans immediately to address crypto mining activity and prevent system degradation.
               Terminate unauthorized processes and isolate affected systems from all networks to stop crypto mining operations.
               Conduct a thorough review of all systems to identify the entry point of the attack and prevent recurrence.
               
               Port Security Officer: Report to shore-based cybersecurity teams and external authorities for forensic analysis and support.
               Electro-Technical Officer: Lead efforts to remove malicious software, restore affected systems using verified backups, and secure network endpoints.""",
    
    [6, 5]: """Initiate a full-scale emergency response, disconnecting all non-essential systems from networks to stop crypto mining activities.
               Shut down compromised systems to prevent further resource hijacking and damage to critical operations.
               Restore systems using verified backups and avoid using automated systems without confirmed security.
               
               Captain: Lead the emergency response, prioritizing crew safety and vessel stability, and declare an emergency to port authorities as per ISPS Code. 
               Chief Engineer: Oversee manual stabilization of critical systems and coordinate with shore-based experts to repair and restore systems.""",
               
    [7, 1]: """Perform standard cybersecurity checks on all systems to detect unauthorized access or data transfers.
               onitor network traffic for unusual HTTPS or DNS query patterns that could indicate exfiltration. 
               Ensure endpoint security software is updated to detect any exfiltration attempts.
               Train crew to report signs of system anomalies or unexpected network activity.""",
               
    [7, 2]: """Enhance monitoring of HTTPS and DNS traffic to identify connections to suspicious domains or servers.
               Conduct security audits to detect unauthorized software or scripts that could facilitate data exfiltration.
               Train crew on recognizing phishing or social engineering attacks that may install exfiltration malware.
               
               Cyber Security Officer: Review user access logs and permissions to ensure no compromised accounts are enabling data exfiltration. Implement stricter authentication for sensitive systems.""",
    
    [7, 3]: """Restrict network access of non-essential functions to critical systems.
               Notify senior officers and shore-based cybersecurity teams of the elevated risk for coordinated response.
               Prepare to isolate networks handling sensitive data to limit exfiltration scope.
               
               Electro-Technical Officer: Use network monitoring tools to detect and block anomalous HTTPS or DNS traffic. 
               Cargo Officer: Audit cargo management systems for unauthorized access or data transfers to ensure sensitive cargo data is secure.""",
               
    [7, 4]: """Activate the incident response plan immediately.
               Block suspicious HTTPS and DNS traffic using firewalls or intrusion prevention systems.
               Isolate affected systems from all networks to stop ongoing exfiltration attempts.
               Escalate to shore-based cybersecurity teams and external authorities for forensic analysis and support.
               
               Port Security Officer: Coordinate with external cybersecurity experts and port authorities to trace exfiltrated data and comply with reporting requirements. 
               Electro-Technical Officer: Lead efforts to isolate compromised systems, block malicious traffic, and restore secure network configurations.""",
    
    [7, 5]: """Initiate a full-scale emergency response. Disconnect all non-essential networks to halt data exfiltration. 
               Shut down compromised systems to prevent further data loss and secure sensitive data.
               Restore systems using verified backups and avoid automated data transfers until security is confirmed.
               
               Captain: Lead the emergency response, prioritizing vessel safety and data security, and declare an emergency to port authorities as per ISPS Code. 
               Port Security Officer: Work with port authorities and cybersecurity specialists to investigate the breach, recover stolen data, and document the incident for regulatory compliance.""",
               
    [8, 1]: """Use tools like RAIM for integrity monitoring. Perform routine checks on GNSS receivers to ensure accurate position reporting.
               Maintain physical security of navigation equipment to prevent tampering with GNSS antennas or receivers.
               Update navigation software and firmware to patch spoofing vulnerabilities.
               Train crew to recognize signs of GNSS spoofing (e.g., minor discrepancies in position, unexpected AIS anomalies).""",
               
    [8, 2]: """Enhance monitoring of GNSS data for gradual position drifts or inconsistencies with other navigation aids.
               Conduct security audits of navigation systems to identify vulnerabilities (e.g., outdated firmware, unsecured network connections).
               Train crew on phishing and social engineering tactics that could install spoofing-enabling malware.
               Prepare backup navigation systems, like inertial navigation or radar, for use if GNSS data becomes unreliable.
               
               Electro-Technical Officer: Monitor GNSS receiver parameters (e.g., signal-to-noise ratio, pseudorange residuals) for spoofing indicators.""",
    
    [8, 3]: """Restrict access to navigation systems to essential personnel.
               Increase logging and analysis of GNSS data for anomalies (e.g., abnormal clock drift, pseudorange residuals).
               Notify senior officers and shore-based teams of elevated risk to coordinate response efforts.
               Prepare contingency plans for manual navigation (e.g., dead reckoning, celestial navigation).
               
               Navigation Officer: Cross-check GNSS-reported positions with alternative navigation aids (e.g., radar, visual landmarks). Prepare to switch to manual navigation if there are discrepancies.
               Chief Engineer: Ensure propulsion and steering systems are ready for manual operation if automated navigation systems are compromised by spoofing.""",
               
    [8, 4]: """Isolate navigation systems from external networks to prevent further spoofing of GNSS signals.
               Verify ship position using alternative methods (radar, visual landmarks, terrestrial radio navigation).
               Adjust course or speed to avoid entering restricted areas due to falsified position data.
               
               Port Security Officer: Coordinate with port authorities and cybersecurity experts to investigate the spoofing incident and ensure safe port entry if near a port.
               Electro-Technical Officer: Lead efforts to isolate GNSS systems, block suspicious network traffic, and verify system integrity using diagnostic tools like RAIM.""",
    
    [8, 5]: """ Disconnect all GNSS-dependent systems from external networks to halt spoofing.
               Rely exclusively on manual navigation methods (dead reckoning, celestial navigation) until the threat is resolved.
               Restore navigation systems using verified backups and avoid automated systems until security is confirmed.
               
               Captain: Lead the emergency response, prioritizing crew and vessel safety, and make navigation decisions based on manual methods. Declare an emergency to port authorities per ISPS Code. 
               Navigation Officer: Oversee manual navigation operations, using alternative methods to ensure accurate positioning, and coordinate with the Electro-Technical Officer to restore secure GNSS functionality.""",

    [9, 1]: """Verify that the Cybersecurity Plan includes procedures for detecting IT flooding (e.g., phishing, DDoS) and OT manipulation, per US Coast Guard requirements.
               Perform regular backups of critical IT and OT data to enable rapid recovery if needed.
               Ensure all software/firmware are updated to patch vulnerabilities.
               Conduct routine training for crew on recognizing phishing, malware, or unusual system performance.""",
               
    [9, 2]: """Use tools like intrusion detection systems to increase monitoring of IT systems (increased traffic, unusual login attempts, malware indicators)
               Audit OT system logs for signs of unauthorized commands or configuration changes, focusing on navigation and propulsion systems.
               Prepare manual overrides for critical OT systems (e.g., navigation, propulsion).
               Train crew on specific attack indicators (e.g., phishing emails, unusual OT data outputs).
               
               Cyber Security Officer: Implement network segmentation to isolate IT from OT systems and enhance monitoring for phishing or DDoS indicators. Review access logs to ensure no compromised accounts are enabling attacks.""",
    
    [9, 3]: """Use MFA to restrict access to IT and OT systems to essential personnel.
               Increase logging and real-time analysis of IT and OT systems for signs of flooding or manipulation (abnormal network traffic or control inputs).
               Notify senior officers and shore-based cybersecurity teams of the elevated risk for coordinated response.
               
               Electro-Technical Officer: Isolate IT systems showing signs of flooding and use diagnostic tools to verify OT system integrity, ensuring no unauthorized commands are executed. 
               Chief Engineer: Prepare engineering systems (e.g., propulsion, steering) for manual operation and train crew on emergency procedures to maintain operational stability.""",
               
    [9, 4]: """Activate incident response plan to contain the attack.
               Verify OT system integrity using diagnostic tools. Switch to manual controls if manipulation is detected.
               Report the incident to flag state and port authorities per ISPS Code requirements.
               Coordinate with shore-based cybersecurity teams and external authorities (such as Coast Guard) for forensic analysis and support.

               
               Electro-Technical Officer: Lead efforts to isolate compromised OT systems, block malicious traffic, and restore secure configurations using verified backups.""",
    
    [9, 5]: """Attack is likely imminent or ongoing. Following emergency protocols.
               Disconnect all potentially compromised IT and OT systems from external networks to halt the attack.
               Operate critical systems (e.g., navigation, propulsion) manually. Avoid automated systems until secure.
               
               Captain: Lead the emergency response, prioritizing crew safety and vessel stability, and declare an emergency to port authorities per ISPS Code.
               Navigational Officer: Oversee manual navigation using alternative methods (e.g., radar, celestial navigation) to ensure safe passage during OT system compromise.""",
               
    [10, 1]: """Perform routine checks on vibration sensors and pump control systems to ensure accurate data and proper functionality.
               Use latest software and firmware related to vibration and pump systems.
               Maintain physical security of sensor and control system hardware to prevent tampering.
               Train crew to recognize signs of system anomalies (e.g., unexpected pump activations, unusual vibration readings).""",
               
    [10, 2]: """Increase the frequency of checks on vibration sensors and pump control systems to detect anomalies.
               Inspect pump control systems and vibration sensors thoroughly to ensure no signs of tampering or unauthorized modifications.
               Set up alerts for unusual vibration patterns or pump activations
               Conduct periodic security audits of pump control systems to identify vulnerabilities.
               Electro-Technical Officer: Review network configurations and security settings for pump control systems and vibration sensors to ensure protection against unauthorized access.""",
    
    [10, 3]: """Use MFA to restrict access to pump control systems and vibration sensors to authorized personnel. 
               Prepare contingency plans for manual operation of pumps, ensuring crew readiness for emergency procedures.
               Consider temporarily disabling automatic pump engagements based on vibration data, requiring manual verification.
               
               Electro-Technical Officer: Implement real-time monitoring of vibration sensor data and pump control commands to detect anomalies indicative of spoofing.
               Chief Engineer: Train engineering crew to manually verify vibration data with proper tools and procedures before engaging pumps.""",
               
    [10, 4]: """Verify system integrity using diagnostic tools. If necessary, reset to factory settings.
               Stop all automatic pump operations triggered by vibration data. Control pumps manually based on operational needs.
               Report the incident to flag state and port authorities per US Coast Guard and coordinate with external cybersecurity teams. .
               
               Chief Engineer: Oversee the isolation of pump control systems and ensure manual operation procedures are followed to maintain operational stability.
               Cyber Security Officer/Electro-Technical Officer: Analyze logs with the cybersecurity team to identify the source of the spoofing attack and secure affected systems.""",
    
    [10, 5]: """ Immediately disconnect all pump control systems and vibration sensors from any networks to halt the attack.
               Operate all pumps manually, following emergency procedures to ensure vessel stability and safety.
               Halt pump operations if there is a risk of engagement by false data, prioritizing safety and environmental protection.
               
               Captain: Authorize the declaration of a cybersecurity incident and engage with company headquarters and port authorities per ISPS Code requirements.
               Chief Engineer: Lead manual operation of all critical pumps, ensuring engineering systems remain stable.""",
}