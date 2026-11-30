"""CHECK VPC and NAT gateway creation"""

import boto3

ec2 = boto3.client("ec2")


def named(items, prefix):
    matches = [
        item
        for item in items
        if any(
            tag.get("Key") == "Name" and (tag.get("Value") or "").startswith(prefix)
            for tag in item.get("Tags") or ()
        )
    ]
    assert matches, f"nothing named {prefix}*"
    assert len(matches) == 1, f"multiple resources ({len(matches)}) named {prefix}*"
    return matches[0]


def default_route(vpc_id: str, subnet_id: str) -> str:
    """Return gateway target for a subnet's 0.0.0.0/0 route, or '' if missing"""
    tables = [
        t
        for t in ec2.describe_route_tables(
            Filters=[{"Name": "vpc-id", "Values": [vpc_id]}]
        )["RouteTables"]
        if t.get("VpcId") == vpc_id
    ]

    table = next(
        (
            t
            for t in tables
            if any(a.get("SubnetId") == subnet_id for a in t.get("Associations", []))
        ),
        None,
    ) or next(
        (
            t
            for t in tables
            if any(a.get("Main") for a in t.get("Associations", []))
        ),
        None,
    )

    if not table:
        return ''

    for route in table.get("Routes", []):
        if route.get("DestinationCidrBlock") == "0.0.0.0/0":
            return route.get("GatewayId") or route.get("NatGatewayId") or ""
    return ''


vpc = named(ec2.describe_vpcs()["Vpcs"], "lab-vpc")
vpc_id = vpc['VpcId']
assert vpc["CidrBlock"] == "10.0.0.0/16", f"unexpected VPC CIDR: {vpc['CidrBlock']}"

subnets = ec2.describe_subnets(
    Filters=[{"Name": "vpc-id", "Values": [vpc["VpcId"]]}]
)["Subnets"]
public = named(subnets, "Lab-subnet-public")
private = named(subnets, "Lab-subnet-private")
assert (public["CidrBlock"], private["CidrBlock"]) == (
    "10.0.25.0/24", "10.0.50.0/24"
), f"unexpected subnet CIDRs: {(public['CidrBlock'], private['CidrBlock'])}"

pub_target = default_route(vpc_id, public["SubnetId"])
priv_target = default_route(vpc_id, private["SubnetId"])
assert pub_target.startswith("igw-"), f"public default route points to {pub_target!r}"
assert priv_target.startswith("nat-"), f"private default route points to {priv_target!r}"

print("Solution OK")
