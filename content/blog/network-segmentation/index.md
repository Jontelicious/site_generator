# Designing Network Trust Boundaries

Segmentation limits which systems can talk. A trust boundary is where that decision must be enforced. A network label alone does not establish a boundary: traffic must pass through a control that applies the policy between zones.

## A fictional lab

The Quill Lab has four fictional zones. The diagram shows permitted request directions. Everything else between zones is denied by default, with replies allowed for established flows.

![Synthetic Quill Lab: User reaches App on HTTPS port 443, Operator reaches App management on port 8443, and App reaches Records on port 9443.](/images/quill-lab-zones.svg)

- **User zone:** Reach only the app's public HTTPS listener on port 443.
- **Operator zone:** Reach only the app's separate management listener on port 8443. The service still needs its own operator authentication and authorization.
- **App zone:** Reach only the Records listener on port 9443. Records accepts requests from the App zone.
- **Records zone:** Serve the app. It has no policy allowing it to initiate connections into another zone.

## Verification checklist

- Match each permitted flow to a purpose, source, destination, protocol, and port. Confirm it receives an application response.
- Confirm the User zone cannot reach the management listener or bypass it through another route. Check the client result and the boundary logs.
- Confirm the Operator zone cannot reach Records directly and Records cannot start a new connection to App.
- Check that allowed replies work without allowing new connections in the reverse direction.
- Repeat for each configured IP family and relevant alternate route. Record what you did not measure.

Network enforcement constrains reachability. It does not establish user identity, prevent misuse of an allowed service, or describe every path. Use the [firewall verification workflow](/blog/firewall-verification/) to record what each check proves.
